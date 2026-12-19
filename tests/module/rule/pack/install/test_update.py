from __future__ import annotations

import json
from asyncio import run
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Tuple

import pytest
import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.pack.exception import SERulePackUnknownError
from hscaffold.module.rule.pack.install.install import RulePackInstall
from tests.extension.registry.source.local_source import LocalSource
from tests.module.rule.pack.project import RulePackProject


class TestUpdate:
    PAGE: ClassVar[str] = '# <a id="rule-1"></a>RULE-1: Own rule\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'
    INDEX: ClassVar[str] = '# Rules\n\n- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **Own rule.** A statement.\n'
    PAGES: ClassVar[str] = ".harness/rules/pages"
    FIRST: ClassVar[Dict[str, str]] = {"TEAM-1": "wombat", "TEAM-2": "quokka", "TEAM-3": "emu"}
    SECOND: ClassVar[Dict[str, str]] = {"TEAM-1": "wombat", "TEAM-3": "emu", "TEAM-4": "numbat"}

    def installed(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> Tuple[RulePackProject, LocalSource]:
        project = RulePackProject(tmp_path / "project")
        project.write(".harness/rules/index.md", self.INDEX)
        project.write(f"{self.PAGES}/RULE-1.md", self.PAGE)
        own = {
            "id": "RULE-1",
            "severity": "error",
            "examples": {
                "broken": ".harness/rules/examples/own-broken.txt",
                "clean": ".harness/rules/examples/own-clean.txt",
            },
            "enforcers": [{"kind": "pattern", "pattern": "ibex", "what": "No ibex."}],
        }
        project.write(f"{self.PAGES}/RULE-1.yaml", yaml.safe_dump(own, sort_keys=False))
        project.write(".harness/rules/examples/own-broken.txt", "ibex\n")
        project.write(".harness/rules/examples/own-clean.txt", "fine\n")
        project.write(".harness/rules/enforcement.json", json.dumps({"rules": {}}))
        project.write("src/a.py", "wombat\nnumbat\n")
        project.write("src/b.py", "wombat\n")
        project.write("src/c.py", "quokka\nemu\n")
        source = RulePackProject.fill(pack_source("rules"), self.FIRST).tag("1.0.0")
        console, _ = project.console()
        assert run(RulePackInstall(project.root, console).add(source.url, assume_yes=True)) == ExitCode.SUCCESS
        return project, source

    def release(self, source: LocalSource) -> None:
        RulePackProject.fill(source, self.SECOND)
        page = (source.folder / "pages/TEAM-1.md").read_text(encoding="utf-8")
        source.with_file("pages/TEAM-1.md", page + "\nChanged in version two.\n")
        source.tag("2.0.0")

    def update(self, project: RulePackProject, name: str = "team-rules", assume_yes: bool = True) -> ExitCode:
        console, _ = project.console()
        return run(RulePackInstall(project.root, console).update(name, assume_yes=assume_yes))

    def severity(self, project: RulePackProject, rule_id: str) -> str:
        return str(yaml.safe_load(project.read(f"{self.PAGES}/{rule_id}.yaml"))["severity"])

    def backlog(self, project: RulePackProject, rule_id: str) -> List[str]:
        return list(yaml.safe_load(project.read(f".harness/rules/backlogs/{rule_id}.yaml"))["files"])

    def turn_off(self, project: RulePackProject, rule_id: str, reason: str) -> None:
        data = yaml.safe_load(project.read("harness.yaml"))
        pack = data["rules"]["packs"][0]
        pack["rules"] = [name for name in pack["rules"] if name != rule_id]
        pack["off"] = [{"rule": rule_id, "reason": reason}]
        project.write("harness.yaml", yaml.safe_dump(data, sort_keys=False))
        lines = project.read(".harness/rules/index.md").splitlines(keepends=True)
        project.write(".harness/rules/index.md", "".join(line for line in lines if f"**{rule_id}**" not in line))
        for relative in (
            f"{self.PAGES}/{rule_id}.md",
            f"{self.PAGES}/{rule_id}.yaml",
            f".harness/rules/backlogs/{rule_id}.yaml",
        ):
            (project.root / relative).unlink()

    def test_a_new_version_replaces_the_pages_and_pins_the_new_version(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project, source = self.installed(tmp_path, pack_source)
        self.release(source)
        assert self.update(project) == ExitCode.SUCCESS
        assert "Changed in version two." in project.read(f"{self.PAGES}/TEAM-1.md")
        packs = yaml.safe_load(project.read("harness.yaml"))["rules"]["packs"]
        assert packs[0]["version"] == "2.0.0"
        assert "2.0.0" in project.read("hscaffold.lock")

    def test_a_new_rule_of_the_new_version_starts_as_a_warning_with_a_backlog(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project, source = self.installed(tmp_path, pack_source)
        self.release(source)
        self.update(project)
        assert self.severity(project, "TEAM-4") == "warning"
        assert self.backlog(project, "TEAM-4") == ["src/a.py"]
        assert "TEAM-4" in project.read(".harness/rules/index.md")
        packs = yaml.safe_load(project.read("harness.yaml"))["rules"]["packs"]
        assert "TEAM-4" in packs[0]["rules"]

    def test_a_new_rule_that_breaks_no_file_still_reports_a_later_new_break(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project, source = self.installed(tmp_path, pack_source)
        RulePackProject.fill(source, {"TEAM-1": "wombat", "TEAM-3": "emu", "TEAM-4": "zebra"})
        source.tag("2.0.0")
        assert self.update(project) == ExitCode.SUCCESS
        assert self.backlog(project, "TEAM-4") == []
        project.write("src/new.py", "zebra\n")
        check_console, stream = project.console()
        assert run(RuleCheck(project.root, check_console).check()) == ExitCode.FAILURE
        assert "src/new.py" in stream.getvalue()

    def test_a_rule_the_new_version_dropped_leaves_with_its_page_entry_and_backlog(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project, source = self.installed(tmp_path, pack_source)
        self.release(source)
        self.update(project)
        assert not project.exists(f"{self.PAGES}/TEAM-2.md")
        assert not project.exists(f"{self.PAGES}/TEAM-2.yaml")
        assert not project.exists(".harness/rules/backlogs/TEAM-2.yaml")
        assert "TEAM-2" not in project.read(".harness/rules/index.md")
        packs = yaml.safe_load(project.read("harness.yaml"))["rules"]["packs"]
        assert "TEAM-2" not in packs[0]["rules"]

    def test_a_rule_turned_off_stays_off_with_its_reason(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project, source = self.installed(tmp_path, pack_source)
        self.turn_off(project, "TEAM-3", "generated code")
        self.release(source)
        assert self.update(project) == ExitCode.SUCCESS
        assert not project.exists(f"{self.PAGES}/TEAM-3.md")
        assert not project.exists(f"{self.PAGES}/TEAM-3.yaml")
        assert not project.exists(".harness/rules/backlogs/TEAM-3.yaml")
        assert "TEAM-3" not in project.read(".harness/rules/index.md")
        pack = yaml.safe_load(project.read("harness.yaml"))["rules"]["packs"][0]
        assert pack["off"] == [{"rule": "TEAM-3", "reason": "generated code"}]
        assert "TEAM-3" not in pack["rules"]
        assert pack["version"] == "2.0.0"

    def test_a_rule_already_there_keeps_its_severity_and_its_backlog(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project, source = self.installed(tmp_path, pack_source)
        page = yaml.safe_load(project.read(f"{self.PAGES}/TEAM-1.yaml"))
        page["severity"] = "error"
        project.write(f"{self.PAGES}/TEAM-1.yaml", yaml.safe_dump(page, sort_keys=False))
        project.write(".harness/rules/backlogs/TEAM-1.yaml", yaml.safe_dump({"rule": "TEAM-1", "files": ["src/a.py"]}))
        self.release(source)
        self.update(project)
        assert self.severity(project, "TEAM-1") == "error"
        assert self.backlog(project, "TEAM-1") == ["src/a.py"]

    def test_the_same_version_changes_nothing(self, tmp_path: Path, pack_source: Callable[[str], LocalSource]) -> None:
        project, _ = self.installed(tmp_path, pack_source)
        before = project.snapshot()
        assert self.update(project) == ExitCode.SUCCESS
        assert project.snapshot() == before

    def test_no_approval_changes_nothing(self, tmp_path: Path, pack_source: Callable[[str], LocalSource]) -> None:
        project, source = self.installed(tmp_path, pack_source)
        self.release(source)
        before = project.snapshot()
        self.update(project, assume_yes=False)
        assert project.snapshot() == before
        store = project.root / ".hscaffold"
        assert not store.exists() or not [path for path in store.iterdir() if path.name.startswith("pack-")]

    def test_an_unknown_name_is_refused(self, tmp_path: Path, pack_source: Callable[[str], LocalSource]) -> None:
        project, _ = self.installed(tmp_path, pack_source)
        before = project.snapshot()
        with pytest.raises(SERulePackUnknownError):
            self.update(project, name="other-rules")
        assert project.snapshot() == before

    def test_the_name_of_a_language_pack_is_refused(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project, _ = self.installed(tmp_path, pack_source)
        before = project.snapshot()
        with pytest.raises(SERulePackUnknownError):
            self.update(project, name="python")
        assert project.snapshot() == before
