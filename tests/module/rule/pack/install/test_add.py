from __future__ import annotations

import json
from asyncio import run
from pathlib import Path
from typing import Callable, ClassVar, Dict, List

import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.pack.install.install import RulePackInstall
from tests.extension.registry.source.local_source import LocalSource
from tests.module.rule.pack.project import RulePackProject


class TestAdd:
    PAGE: ClassVar[str] = '# <a id="rule-1"></a>RULE-1: Own rule\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'
    INDEX: ClassVar[str] = '# Rules\n\n- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **Own rule.** A statement.\n'
    PAGES: ClassVar[str] = ".harness/rules/pages"
    WORDS: ClassVar[Dict[str, str]] = {"TEAM-1": "wombat", "TEAM-2": "quokka"}

    def project(self, tmp_path: Path, rules: str = "") -> RulePackProject:
        project = RulePackProject(tmp_path / "project", rules)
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
        project.write("CLAUDE.md", "# Demo\n")
        project.write(".claude/rules/index.md", "# Rules\n")
        project.write("src/a.py", "wombat\nnumbat\n")
        project.write("src/b.py", "wombat\n")
        project.write("src/c.py", "quokka\n")
        project.write("src/d.py", "fine\n")
        return project

    def pack(self, pack_source: Callable[[str], LocalSource], words: Dict[str, str]) -> LocalSource:
        return RulePackProject.fill(pack_source("rules"), words).tag("1.0.0")

    def severity(self, project: RulePackProject, rule_id: str) -> str:
        return str(yaml.safe_load(project.read(f"{self.PAGES}/{rule_id}.yaml"))["severity"])

    def backlog(self, project: RulePackProject, rule_id: str) -> List[str]:
        return list(yaml.safe_load(project.read(f".harness/rules/backlogs/{rule_id}.yaml"))["files"])

    def test_an_approved_pack_writes_its_rules_as_warnings_with_their_backlogs(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = self.pack(pack_source, self.WORDS)
        console, _ = project.console()
        code = run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        assert code == ExitCode.SUCCESS
        assert self.severity(project, "TEAM-1") == "warning"
        assert self.severity(project, "TEAM-2") == "warning"
        assert self.backlog(project, "TEAM-1") == ["src/a.py", "src/b.py"]
        assert self.backlog(project, "TEAM-2") == ["src/c.py"]
        index = project.read(".harness/rules/index.md")
        assert "TEAM-1" in index
        assert "TEAM-2" in index
        assert project.exists(f"{self.PAGES}/TEAM-1.md")

    def test_the_pack_is_recorded_in_the_rules_packs_of_harness_yaml(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = self.pack(pack_source, self.WORDS)
        console, _ = project.console()
        run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        packs = yaml.safe_load(project.read("harness.yaml"))["rules"]["packs"]
        assert len(packs) == 1
        assert packs[0]["name"] == "team-rules"
        assert packs[0]["version"] == "1.0.0"
        assert packs[0]["source"] == source.url
        assert sorted(packs[0]["rules"]) == ["TEAM-1", "TEAM-2"]
        assert not packs[0].get("off")

    def test_the_version_hash_and_signature_are_pinned_in_the_lock(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = self.pack(pack_source, self.WORDS)
        console, _ = project.console()
        run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        pin = PackSource(project.root).lock.read(project.root).find(PackKind.RULE, "team-rules")
        assert pin is not None
        assert pin.version == "1.0.0"
        assert pin.hash
        assert pin.signed
        packs = yaml.safe_load(project.read("harness.yaml"))["rules"]["packs"]
        assert packs[0]["signature"] == pin.signature

    def test_the_preview_names_each_rule_with_its_kinds_severity_and_backlog_size(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = self.pack(pack_source, self.WORDS)
        before = len(project.read(".harness/rules/index.md").encode("utf-8"))
        console, stream = project.console()
        run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        added = len(project.read(".harness/rules/index.md").encode("utf-8")) - before
        lines = stream.getvalue().splitlines()
        first = [line.split() for line in lines if "TEAM-1" in line and "warning" in line]
        second = [line.split() for line in lines if "TEAM-2" in line and "warning" in line]
        assert any("pattern" in words and "2" in words for words in first)
        assert any("pattern" in words and "1" in words for words in second)
        assert "team-rules" in stream.getvalue()
        assert "1.0.0" in stream.getvalue()
        assert str(added) in stream.getvalue().split()

    def test_a_rule_whose_scope_holds_no_file_starts_as_an_error(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = RulePackProject.fill(pack_source("rules"), {**self.WORDS, "TEAM-3": "koala"})
        rule = {
            "id": "TEAM-3",
            "scope": {"paths": ["nowhere/**"]},
            "examples": {"broken": "examples/TEAM-3/broken.txt", "clean": "examples/TEAM-3/clean.txt"},
            "enforcers": [{"kind": "pattern", "pattern": "koala", "what": "No koala."}],
        }
        source.with_file("pages/TEAM-3.yaml", yaml.safe_dump(rule, sort_keys=False))
        source.with_file("examples/TEAM-3/broken.txt", "koala\n").with_file("examples/TEAM-3/clean.txt", "fine\n")
        source.tag("1.0.0")
        console, _ = project.console()
        run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        assert self.severity(project, "TEAM-3") == "error"
        assert self.severity(project, "TEAM-1") == "warning"

    def test_a_new_file_that_breaks_a_rule_added_to_clean_code_fails_the_check(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = self.pack(pack_source, {"TEAM-1": "zebra", "TEAM-2": "okapi"})
        console, _ = project.console()
        run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        assert self.severity(project, "TEAM-1") == "warning"
        assert self.backlog(project, "TEAM-1") == []
        project.write("src/new.py", "zebra\n")
        check_console, stream = project.console()
        assert run(RuleCheck(project.root, check_console).check()) == ExitCode.FAILURE
        assert "src/new.py" in stream.getvalue()

    def test_the_start_severity_error_of_the_project_is_followed(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path, "rules:\n  start-severity: error\n")
        source = self.pack(pack_source, self.WORDS)
        console, _ = project.console()
        code = run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        assert code == ExitCode.SUCCESS
        assert self.severity(project, "TEAM-1") == "error"
        assert self.severity(project, "TEAM-2") == "error"
        assert self.backlog(project, "TEAM-1") == ["src/a.py", "src/b.py"]

    def test_the_rules_of_the_project_keep_their_severity(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = self.pack(pack_source, self.WORDS)
        own_page = project.read(f"{self.PAGES}/RULE-1.md")
        own_file = project.read(f"{self.PAGES}/RULE-1.yaml")
        console, _ = project.console()
        run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        assert project.read(f"{self.PAGES}/RULE-1.md") == own_page
        assert project.read(f"{self.PAGES}/RULE-1.yaml") == own_file
        assert self.severity(project, "RULE-1") == "error"
        assert "RULE-1" in project.read(".harness/rules/index.md")

    def test_an_answer_of_yes_at_the_prompt_works_as_the_yes_option(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = self.pack(pack_source, self.WORDS)
        console, _ = project.console(answers=["y"], attended=True)
        code = run(RulePackInstall(project.root, console).add(source.url))
        assert code == ExitCode.SUCCESS
        assert self.severity(project, "TEAM-1") == "warning"
        packs = yaml.safe_load(project.read("harness.yaml"))["rules"]["packs"]
        assert packs[0]["name"] == "team-rules"

    def test_the_rule_check_succeeds_after_the_pack_is_added(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = self.pack(pack_source, self.WORDS)
        console, _ = project.console()
        run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        check_console, stream = project.console()
        assert run(RuleCheck(project.root, check_console).check()) == ExitCode.SUCCESS, stream.getvalue()

    def test_the_next_step_names_the_upgrade_command(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = self.pack(pack_source, self.WORDS)
        console, stream = project.console()
        run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        assert "hscaffold upgrade" in stream.getvalue()
