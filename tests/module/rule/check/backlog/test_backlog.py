from __future__ import annotations

import json
from asyncio import run
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.pack.backlog.backlog import RuleBacklogFile
from tests.module.rule.pack.project import RulePackProject


class TestBacklog:
    PAGE: ClassVar[str] = '# <a id="{anchor}"></a>{id}: Title\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'
    ENTRY: ClassVar[str] = '- <a id="{anchor}"></a>[**{id}**](pages/{id}.md) **Title.** A statement.\n'
    RULES_DIR: ClassVar[str] = ".harness/rules"
    COUNT: ClassVar[int] = 14

    def project(self, root: Path, severity: str = "warning", rules: Optional[Dict[str, str]] = None) -> RulePackProject:
        words = rules if rules else {"RULE-1": "forbidden"}
        project = RulePackProject(root)
        project.write(f"{self.RULES_DIR}/index.md", "# Rules\n\n" + "".join(self.index_line(rule) for rule in words))
        project.write(f"{self.RULES_DIR}/enforcement.json", json.dumps({"rules": {}}))
        project.write("CLAUDE.md", "# Demo\n")
        project.write(".claude/rules/index.md", "# Rules\n")
        for rule, word in words.items():
            folder = "src" if rule == "RULE-1" else "lib"
            project.write(f"{self.RULES_DIR}/pages/{rule}.md", self.PAGE.format(anchor=rule.lower(), id=rule))
            project.write(f"{self.RULES_DIR}/examples/{rule}/broken.txt", f"this is {word}\n")
            project.write(f"{self.RULES_DIR}/examples/{rule}/clean.txt", "this is fine\n")
            definition = {
                "id": rule,
                "severity": severity,
                "scope": {"paths": [f"{folder}/**"]},
                "examples": {
                    "broken": f"{self.RULES_DIR}/examples/{rule}/broken.txt",
                    "clean": f"{self.RULES_DIR}/examples/{rule}/clean.txt",
                },
                "enforcers": [{"kind": "pattern", "pattern": word, "what": f"No {word} text."}],
            }
            project.write(f"{self.RULES_DIR}/pages/{rule}.yaml", yaml.safe_dump(definition, sort_keys=False))
        return project

    def index_line(self, rule: str) -> str:
        return self.ENTRY.format(anchor=rule.lower(), id=rule)

    def names(self, folder: str = "src") -> List[str]:
        return [f"{folder}/f{number:02d}.txt" for number in range(self.COUNT)]

    def old_files(self, project: RulePackProject, folder: str = "src", word: str = "forbidden") -> None:
        for name in self.names(folder):
            project.write(name, f"this is {word}\n")

    def backlog(self, project: RulePackProject, files: List[str], rule: str = "RULE-1") -> Path:
        path = RuleBacklogFile(project.root).path(RulesConfig(), rule)
        project.write(path.relative_to(project.root).as_posix(), yaml.safe_dump({"rule": rule, "files": files}))
        return path

    def left(self, path: Path) -> List[str]:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        return list(data["files"])

    def check(self, project: RulePackProject, only: Optional[str] = None) -> Tuple[ExitCode, str]:
        console, stream = project.console()
        code = run(RuleCheck(project.root, console=console).check(only=only))
        return code, " ".join(stream.getvalue().split())

    def test_a_file_fixed_among_fourteen_leaves_a_backlog_of_thirteen_and_succeeds(self, tmp_path: Path) -> None:
        project = self.project(tmp_path / "project")
        self.old_files(project)
        path = self.backlog(project, self.names())
        project.write("src/f00.txt", "this is fine\n")
        code, output = self.check(project)
        assert code == ExitCode.SUCCESS
        assert self.left(path) == self.names()[1:]
        assert len(self.left(path)) == 13
        assert "Backlog RULE-1: 13 files left warning" in output

    def test_a_backlog_of_one_file_says_one_file_left(self, tmp_path: Path) -> None:
        project = self.project(tmp_path / "project")
        project.write("src/f00.txt", "this is forbidden\n")
        self.backlog(project, ["src/f00.txt"])
        code, output = self.check(project)
        assert code == ExitCode.SUCCESS
        assert "Backlog RULE-1: 1 file left warning" in output

    def test_a_second_check_changes_no_file(self, tmp_path: Path) -> None:
        project = self.project(tmp_path / "project")
        self.old_files(project)
        self.backlog(project, self.names())
        project.write("src/f00.txt", "this is fine\n")
        self.check(project)
        after_first = project.snapshot()
        code, _ = self.check(project)
        assert code == ExitCode.SUCCESS
        assert project.snapshot() == after_first

    def test_a_fixed_file_that_breaks_again_fails_and_is_named(self, tmp_path: Path) -> None:
        project = self.project(tmp_path / "project")
        self.old_files(project)
        project.write("src/f00.txt", "this is fine\n")
        self.backlog(project, self.names()[1:])
        project.write("src/f00.txt", "this is forbidden again\n")
        code, output = self.check(project)
        assert code == ExitCode.FAILURE
        assert "Break RULE-1: src/f00.txt FAIL" in output

    def test_a_new_file_that_breaks_the_rule_fails_and_is_named(self, tmp_path: Path) -> None:
        project = self.project(tmp_path / "project")
        self.old_files(project)
        self.backlog(project, self.names())
        project.write("src/brand-new.txt", "this is forbidden\n")
        code, output = self.check(project)
        assert code == ExitCode.FAILURE
        assert "Break RULE-1: src/brand-new.txt FAIL" in output
        assert "Break RULE-1: src/f01.txt" not in output

    def test_a_rule_turned_into_an_error_fails_and_names_each_file_left(self, tmp_path: Path) -> None:
        project = self.project(tmp_path / "project", severity="error")
        self.old_files(project)
        project.write("src/f00.txt", "this is fine\n")
        self.backlog(project, self.names()[1:])
        code, output = self.check(project)
        assert code == ExitCode.FAILURE
        for name in self.names()[1:]:
            assert f"Backlog RULE-1: {name} FAIL" in output
        assert "Backlog RULE-1: src/f00.txt" not in output

    def test_the_verdict_of_a_rule_with_thirteen_open_files_names_the_kind_once(self, tmp_path: Path) -> None:
        project = self.project(tmp_path / "project", severity="error")
        self.old_files(project)
        project.write("src/f00.txt", "this is fine\n")
        self.backlog(project, self.names()[1:])
        _, output = self.check(project)
        assert output.count("backlog open") == 1

    def test_a_project_with_no_backlog_prints_no_backlog_line_and_writes_no_file(self, tmp_path: Path) -> None:
        project = self.project(tmp_path / "project")
        self.old_files(project)
        before = project.snapshot()
        code, output = self.check(project)
        assert code == ExitCode.SUCCESS
        assert "Backlog" not in output
        assert "Break" not in output
        assert not project.exists(f"{self.RULES_DIR}/backlogs")
        assert project.snapshot() == before

    def test_only_one_rule_judges_only_the_backlog_of_that_rule(self, tmp_path: Path) -> None:
        project = self.project(tmp_path / "project", rules={"RULE-1": "forbidden", "RULE-2": "banned"})
        self.old_files(project)
        project.write("lib/a.txt", "this is fine\n")
        project.write("lib/new.txt", "this is banned\n")
        self.backlog(project, self.names())
        other = self.backlog(project, ["lib/a.txt"], rule="RULE-2")
        before = other.read_bytes()
        code, output = self.check(project, only="RULE-1")
        assert code == ExitCode.SUCCESS
        assert "RULE-2" not in output
        assert other.read_bytes() == before
        full_code, full_output = self.check(project)
        assert full_code == ExitCode.FAILURE
        assert "Break RULE-2: lib/new.txt FAIL" in full_output
        assert self.left(other) == []
