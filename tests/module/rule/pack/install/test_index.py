from __future__ import annotations

from asyncio import run
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional

import pytest
import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.source.exception import (
    SEPackSourceIndexMissingError,
    SEPackSourceIndexNameError,
    SEPackSourceIndexUnsignedError,
    SEPackSourceWithdrawnError,
)
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.rule.pack.install.install import RulePackInstall
from tests.extension.registry.source.local_source import LocalSource
from tests.module.rule.pack.project import RulePackProject


class TestRulePackIndex:
    WORDS: ClassVar[Dict[str, str]] = {"TEAM-1": "wombat", "TEAM-2": "quokka"}
    TAG: ClassVar[str] = "v1"

    def project(self, tmp_path: Path, indexes: List[LocalSource]) -> RulePackProject:
        listed = [{"url": index.url, "tag": self.TAG} for index in indexes]
        packs = yaml.safe_dump({"packs": {"index": listed}}, sort_keys=False) if indexes else ""
        project = RulePackProject(tmp_path / "project", packs)
        project.write(".harness/rules/index.md", "# Rules\n")
        project.write("src/a.py", "wombat\n")
        return project

    def pack(self, pack_source: Callable[[str], LocalSource]) -> LocalSource:
        source = RulePackProject.fill(pack_source("rules"), self.WORDS)
        source.manifest_text += "licence: Apache-2.0\n"
        return source.tag("1.0.0")

    def index(
        self,
        pack_source: Callable[[str], LocalSource],
        folder: str,
        name: str,
        url: str,
        withdrawn: Optional[str] = None,
        signing: str = "trusted",
    ) -> LocalSource:
        entry = {"name": name, "kind": "rule", "source": url, "owner": "Pack Author"}
        if withdrawn:
            entry["withdrawn"] = withdrawn
        source = pack_source(folder)
        source.with_file("hscaffold-index.yaml", yaml.safe_dump({"packs": [entry]}, sort_keys=False))
        return source.tag(self.TAG, signing=signing)

    def add(self, project: RulePackProject) -> ExitCode:
        console, _ = project.console()
        return run(RulePackInstall(project.root, console).add("team-rules", assume_yes=True))

    def assert_untouched(self, project: RulePackProject, before: Dict[str, bytes]) -> None:
        assert project.snapshot() == before
        store = project.root / ".hscaffold"
        assert not store.exists() or not [path for path in store.iterdir() if path.name.startswith(("pack-", "index-"))]

    def test_a_name_the_first_index_lacks_is_resolved_in_the_second(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        pack = self.pack(pack_source)
        first = self.index(pack_source, "first-index", "other-rules", pack.url)
        second = self.index(pack_source, "second-index", "team-rules", pack.url)
        project = self.project(tmp_path, [first, second])
        assert self.add(project) == ExitCode.SUCCESS
        assert project.exists(".harness/rules/pages/TEAM-1.md")
        assert project.exists(".harness/rules/pages/TEAM-2.md")
        assert "TEAM-1" in project.read(".harness/rules/index.md")
        recorded = yaml.safe_load(project.read("harness.yaml"))["rules"]["packs"]
        assert [(item["name"], item["source"]) for item in recorded] == [("team-rules", pack.url)]
        pin = PackSource(project.root).lock.read(project.root).find(PackKind.RULE, "team-rules")
        assert pin is not None
        assert pin.source == pack.url
        assert pin.index == f"{second.url}@{self.TAG}"
        assert pin.licence == "Apache-2.0"

    def test_a_name_without_packs_index_is_refused_naming_the_key(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path, [])
        before = project.snapshot()
        with pytest.raises(SEPackSourceIndexMissingError) as refusal:
            self.add(project)
        assert "packs.index" in refusal.value.cause
        self.assert_untouched(project, before)

    def test_a_name_no_index_holds_is_refused(self, tmp_path: Path, pack_source: Callable[[str], LocalSource]) -> None:
        pack = self.pack(pack_source)
        index = self.index(pack_source, "first-index", "other-rules", pack.url)
        project = self.project(tmp_path, [index])
        before = project.snapshot()
        with pytest.raises(SEPackSourceIndexNameError):
            self.add(project)
        self.assert_untouched(project, before)

    def test_a_withdrawn_entry_is_refused_with_its_reason(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        pack = self.pack(pack_source)
        reason = "It ships a broken enforcer."
        index = self.index(pack_source, "first-index", "team-rules", pack.url, withdrawn=reason)
        project = self.project(tmp_path, [index])
        before = project.snapshot()
        with pytest.raises(SEPackSourceWithdrawnError) as refusal:
            self.add(project)
        assert reason in refusal.value.cause
        self.assert_untouched(project, before)

    @pytest.mark.parametrize("signing", ["none", "untrusted"])
    def test_an_index_whose_tag_does_not_verify_is_refused(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource], signing: str
    ) -> None:
        pack = self.pack(pack_source)
        index = self.index(pack_source, "first-index", "team-rules", pack.url, signing=signing)
        project = self.project(tmp_path, [index])
        before = project.snapshot()
        with pytest.raises(SEPackSourceIndexUnsignedError):
            self.add(project)
        self.assert_untouched(project, before)
