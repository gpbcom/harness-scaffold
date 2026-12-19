from __future__ import annotations

import json
from asyncio import run
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional, Tuple

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.pack.check.check import RulePackCheck
from hscaffold.module.rule.pack.language.language import LanguageRuleFiles
from tests.extension.registry.source.local_source import LocalSource
from tests.module.rule.pack.project import RulePackProject


class TestRulePackCheck:
    NAME: ClassVar[str] = "team-rules"
    RULES_DIR: ClassVar[str] = ".harness/rules"
    LANGUAGE_RULE: ClassVar[str] = "one-class-per-file"
    ENTRY: ClassVar[str] = '- <a id="rule-2"></a>[**RULE-2**](pages/RULE-2.md) **Title.** A statement.\n'
    PAGE: ClassVar[str] = '# <a id="rule-2"></a>RULE-2: Title\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'
    RULE_FILE: ClassVar[str] = (
        "id: RULE-2\nexamples:\n  broken: examples/broken.txt\n  clean: examples/clean.txt\n"
        "enforcers:\n  - {kind: pattern, pattern: banned, what: No banned text.}\n"
    )
    REGISTRY: ClassVar[str] = json.dumps(
        {"rules": {"RULE-2": [{"kind": "test", "path": "tests/test_a.py", "what": "Proves it."}]}}
    )
    LEFT: ClassVar[Dict[str, Tuple[str, str]]] = {
        "index entry": (f"{RULES_DIR}/index.md", "# Rules\n\n" + ENTRY),
        "page": (f"{RULES_DIR}/pages/RULE-2.md", PAGE),
        "rule file": (f"{RULES_DIR}/pages/RULE-2.yaml", RULE_FILE),
        "registry key": (f"{RULES_DIR}/enforcement.json", REGISTRY),
    }

    def install(
        self,
        pack_source: Callable[[str], LocalSource],
        root: Path,
        range_text: str = ">=0.0.0",
        engine_version: Optional[str] = None,
        source_name: str = "team",
    ) -> Tuple[LocalSource, PackPin]:
        source = pack_source(source_name)
        RulePackProject.fill(
            source, {"RULE-1": "forbidden", "RULE-2": "banned"}, name=self.NAME, engine=range_text
        ).tag("1.0.0")
        packs = PackSource(root, engine_version=engine_version)
        pin = packs.install(run(packs.preview(PackKind.RULE, source.url, "1.0.0")))
        return source, pin

    def entry(self, source: str, version: str, signature: str, off: bool = False) -> Dict[str, JsonValue]:
        data: Dict[str, JsonValue] = {
            "name": self.NAME,
            "version": version,
            "source": source,
            "signature": signature,
            "rules": ["RULE-1"] if off else ["RULE-1", "RULE-2"],
        }
        if off:
            data["off"] = [{"rule": "RULE-2", "reason": "Generated code."}]
        return data

    def project(self, root: Path, packs: List[Dict[str, JsonValue]]) -> RulePackProject:
        project = RulePackProject(root, rules=yaml.safe_dump({"rules": {"packs": packs}}))
        project.write(f"{self.RULES_DIR}/index.md", "# Rules\n\n")
        return project

    def installed(
        self,
        pack_source: Callable[[str], LocalSource],
        tmp_path: Path,
        off: bool = False,
        version: Optional[str] = None,
        range_text: str = ">=0.0.0",
        engine_version: Optional[str] = None,
        source_name: str = "team",
    ) -> RulePackProject:
        root = tmp_path / "project"
        source, pin = self.install(pack_source, root, range_text, engine_version, source_name)
        entry = self.entry(source.url, version or pin.version, str(pin.signature), off)
        return self.project(root, [entry])

    def findings(self, project: RulePackProject) -> List[RuleFinding]:
        config = HarnessConfigFile().load(project.root / "harness.yaml")
        settings = config.rules if config.rules else RulesConfig()
        report = RuleCheck(project.root).inspect(settings)
        return RulePackCheck(project.root).findings(config, report)

    def config(self, project: RulePackProject) -> HarnessConfig:
        return HarnessConfigFile().load(project.root / "harness.yaml")

    def test_a_project_with_no_packs_gives_no_finding_and_reads_no_lock(self, tmp_path: Path) -> None:
        project = RulePackProject(tmp_path / "project")
        project.write("hscaffold.lock", "{ this is not a lock")
        project.write(f"{self.RULES_DIR}/index.md", "# Rules\n\n")
        assert self.findings(project) == []

    def test_a_rules_section_with_no_packs_gives_no_finding_and_reads_no_lock(self, tmp_path: Path) -> None:
        project = RulePackProject(tmp_path / "project", rules="rules:\n  id-prefix: RULE\n")
        project.write("hscaffold.lock", "{ this is not a lock")
        project.write(f"{self.RULES_DIR}/index.md", "# Rules\n\n")
        assert self.findings(project) == []

    def test_a_pack_in_order_gives_no_finding(self, pack_source: Callable[[str], LocalSource], tmp_path: Path) -> None:
        assert self.findings(self.installed(pack_source, tmp_path)) == []

    def test_a_pack_with_no_pin_is_invalid(self, tmp_path: Path) -> None:
        project = self.project(
            tmp_path / "project", [self.entry("file:///nowhere/team", "1.0.0", "ssh:SHA256:unknown")]
        )
        found = self.findings(project)
        assert [finding.kind for finding in found] == [FindingKind.PACK_INVALID]
        assert found[0].subject is not None
        assert found[0].subject.startswith(f"{self.NAME}: ")
        assert found[0].file == "harness.yaml"
        assert found[0].rule_id is None

    def test_a_stored_copy_that_was_changed_is_invalid(
        self, pack_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        project = self.installed(pack_source, tmp_path)
        folder = PackStore(project.root).folder(PackKind.RULE, self.NAME)
        (folder / "changed.txt").write_text("not in the pack\n", encoding="utf-8")
        found = self.findings(project)
        assert [finding.kind for finding in found] == [FindingKind.PACK_INVALID]
        assert found[0].subject is not None
        assert found[0].subject.startswith(f"{self.NAME}: ")
        assert found[0].file == "harness.yaml"

    def test_a_missing_stored_copy_is_invalid(self, pack_source: Callable[[str], LocalSource], tmp_path: Path) -> None:
        project = self.installed(pack_source, tmp_path)
        PackStore(project.root).delete(PackKind.RULE, self.NAME)
        found = self.findings(project)
        assert [finding.kind for finding in found] == [FindingKind.PACK_INVALID]
        assert found[0].subject is not None
        assert found[0].subject.startswith(f"{self.NAME}: ")

    def test_a_version_that_differs_from_the_pin_is_invalid(
        self, pack_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        project = self.installed(pack_source, tmp_path, version="2.0.0")
        found = self.findings(project)
        assert [finding.kind for finding in found] == [FindingKind.PACK_INVALID]
        assert found[0].subject is not None
        assert found[0].subject.startswith(f"{self.NAME}: ")
        assert found[0].file == "harness.yaml"
        assert found[0].rule_id is None

    def test_an_engine_range_that_no_longer_fits_is_invalid(
        self, pack_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        project = self.installed(pack_source, tmp_path, range_text=">=999.0.0", engine_version="999.0.0")
        found = self.findings(project)
        assert [finding.kind for finding in found] == [FindingKind.PACK_INVALID]
        assert found[0].subject is not None
        assert found[0].subject.startswith(f"{self.NAME}: ")
        assert found[0].file == "harness.yaml"

    def test_the_reasons_of_two_invalid_packs_differ(
        self, pack_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        changed = self.installed(pack_source, tmp_path / "one")
        (PackStore(changed.root).folder(PackKind.RULE, self.NAME) / "changed.txt").write_text("x\n", encoding="utf-8")
        newer = self.installed(pack_source, tmp_path / "two", version="2.0.0", source_name="other")
        assert self.findings(changed)[0].subject != self.findings(newer)[0].subject

    def test_a_rule_turned_off_with_nothing_left_gives_no_finding(
        self, pack_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        assert self.findings(self.installed(pack_source, tmp_path, off=True)) == []

    @pytest.mark.parametrize("left", sorted(LEFT))
    def test_a_rule_turned_off_whose_file_came_back_is_reported(
        self, pack_source: Callable[[str], LocalSource], tmp_path: Path, left: str
    ) -> None:
        project = self.installed(pack_source, tmp_path, off=True)
        relative, text = self.LEFT[left]
        project.write(relative, text)
        found = self.findings(project)
        assert [finding.kind for finding in found] == [FindingKind.RULE_OFF_PRESENT]
        assert found[0].rule_id == "RULE-2"
        assert found[0].subject == relative
        assert found[0].file == relative

    def test_a_rule_turned_off_is_reported_once_whatever_came_back(
        self, pack_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        project = self.installed(pack_source, tmp_path, off=True)
        for relative, text in self.LEFT.values():
            project.write(relative, text)
        found = self.findings(project)
        assert [finding.kind for finding in found] == [FindingKind.RULE_OFF_PRESENT]
        assert found[0].rule_id == "RULE-2"

    def test_a_language_pack_entry_needs_no_pin(self, tmp_path: Path) -> None:
        language: Dict[str, JsonValue] = {
            "name": "python",
            "version": "0.1.0",
            "source": "registry",
            "off": [{"rule": self.LANGUAGE_RULE, "reason": "Generated code."}],
        }
        assert self.findings(self.project(tmp_path / "project", [language])) == []

    def test_a_language_rule_turned_off_whose_enforcer_file_is_there_again_is_reported(self, tmp_path: Path) -> None:
        language: Dict[str, JsonValue] = {
            "name": "python",
            "version": "0.1.0",
            "source": "registry",
            "off": [{"rule": self.LANGUAGE_RULE, "reason": "Generated code."}],
        }
        project = self.project(tmp_path / "project", [language])
        paths = LanguageRuleFiles(project.root).paths(self.config(project), "python", self.LANGUAGE_RULE)
        assert len(paths) > 1
        relative = paths[0].relative_to(project.root).as_posix()
        project.write(relative, "x = 1\n")
        found = self.findings(project)
        assert [finding.kind for finding in found] == [FindingKind.RULE_OFF_PRESENT]
        assert found[0].rule_id == self.LANGUAGE_RULE
        assert found[0].subject == relative
        assert found[0].file == relative
