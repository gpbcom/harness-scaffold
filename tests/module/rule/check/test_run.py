from __future__ import annotations

import io
import json
import os
from asyncio import run
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

import pytest
import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.exception import SERuleRegistryUnreadableError, SERuleUnknownError


class TestRun:
    HARNESS: ClassVar[str] = """project:
  name: demo
languages: [python]
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  rules: true
"""
    PAGE: ClassVar[str] = '# <a id="{anchor}"></a>{id}: Title\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'

    @staticmethod
    def write(path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    @staticmethod
    def snapshot(root: Path) -> Dict[str, Tuple[bytes, int]]:
        result: Dict[str, Tuple[bytes, int]] = {}
        for folder, _, names in os.walk(root):
            for name in names:
                path = Path(folder) / name
                result[str(path)] = (path.read_bytes(), path.stat().st_mtime_ns)
        return result

    def project(
        self,
        root: Path,
        rule_ids: List[str],
        registry: Optional[Dict[str, List[Tuple[str, str]]]] = None,
        pages: bool = True,
    ) -> None:
        self.write(root / "harness.yaml", self.HARNESS)
        lines = "".join(
            f'- <a id="{rule_id.lower()}"></a>[**{rule_id}**](pages/{rule_id}.md) **Title.** A statement.\n'
            for rule_id in rule_ids
        )
        self.write(root / ".harness/rules/index.md", "# Rules\n\n" + lines)
        for rule_id in rule_ids if pages else []:
            self.write(
                root / f".harness/rules/pages/{rule_id}.md", self.PAGE.format(anchor=rule_id.lower(), id=rule_id)
            )
        rules = {
            rule_id: [{"kind": kind, "path": path, "what": "Proves it."} for kind, path in enforcers]
            for rule_id, enforcers in (registry or {}).items()
        }
        self.write(root / ".harness/rules/enforcement.json", json.dumps({"rules": rules}))
        self.write(root / "tests/test_a.py", "x\n")
        self.write(root / "CLAUDE.md", "# Demo\n")
        self.write(root / ".claude/rules/index.md", "# Rules\n")
        self.write(root / "agents/reviewer.md", "x\n")

    def rule_file(self, root: Path, rule_id: str, expression: str, broken: str, clean: str) -> None:
        data = {
            "id": rule_id,
            "examples": {"broken": broken, "clean": clean},
            "enforcers": [{"kind": "pattern", "pattern": expression, "what": "No forbidden text."}],
        }
        self.write(root / f".harness/rules/pages/{rule_id}.yaml", yaml.safe_dump(data, sort_keys=False))

    def flow(self, root: Path) -> Tuple[RuleCheck, io.StringIO]:
        stream = io.StringIO()
        probe = ModeProbe(
            environment={"NO_COLOR": "1", "COLUMNS": "200"}, stdout=stream, stdin=io.StringIO(""), non_interactive=True
        )
        return RuleCheck(root, console=TerminalConsole(probe=probe)), stream

    def test_a_project_whose_rules_are_all_enforced_succeeds_and_prints_done(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            ["RULE-1", "RULE-2"],
            {
                "RULE-1": [("test", "tests/test_a.py"), ("agent", "agents/reviewer.md")],
                "RULE-2": [("test", "tests/test_a.py")],
            },
        )
        flow, stream = self.flow(tmp_path)
        assert run(flow.check()) == ExitCode.SUCCESS
        output = stream.getvalue()
        assert "All 2 rules are enforced and within the budget." in " ".join(output.split())
        assert "project: demo" in output

    def test_a_second_run_leaves_every_file_unchanged(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1"], {"RULE-1": [("test", "tests/test_a.py")]})
        before = self.snapshot(tmp_path)
        run(self.flow(tmp_path)[0].check())
        after_first = self.snapshot(tmp_path)
        run(self.flow(tmp_path)[0].check())
        assert after_first == before
        assert self.snapshot(tmp_path) == before

    def test_a_rule_with_no_entry_in_the_registry_fails(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1", "RULE-2"], {"RULE-1": [("test", "tests/test_a.py")]})
        flow, stream = self.flow(tmp_path)
        assert run(flow.check()) == ExitCode.FAILURE
        assert "FAIL unenforced" in " ".join(stream.getvalue().split())

    def test_an_agent_only_rule_fails(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-3"], {"RULE-3": [("agent", "agents/reviewer.md")]})
        flow, stream = self.flow(tmp_path)
        assert run(flow.check()) == ExitCode.FAILURE
        assert "FAIL reading only" in " ".join(stream.getvalue().split())

    def test_a_missing_page_fails_and_the_check_goes_on(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1", "RULE-2"], {"RULE-2": [("agent", "agents/reviewer.md")]}, pages=False)
        flow, stream = self.flow(tmp_path)
        assert run(flow.check()) == ExitCode.FAILURE
        output = " ".join(stream.getvalue().split())
        assert "FAIL page missing, unenforced" in output
        assert "FAIL page missing, reading only" in output

    def test_only_checks_one_rule(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1", "RULE-2"], {"RULE-1": [("test", "tests/test_a.py")]})
        flow, _ = self.flow(tmp_path)
        assert run(flow.check(only="RULE-1")) == ExitCode.SUCCESS

    def test_only_an_unknown_rule_is_refused(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1"], {"RULE-1": [("test", "tests/test_a.py")]})
        with pytest.raises(SERuleUnknownError):
            run(self.flow(tmp_path)[0].check(only="RULE-77"))

    def test_an_invalid_registry_raises_an_error_with_the_usage_exit_code(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1"], {})
        self.write(tmp_path / ".harness/rules/enforcement.json", '{\n  "rules": {\n')
        with pytest.raises(SERuleRegistryUnreadableError) as caught:
            run(self.flow(tmp_path)[0].check())
        assert caught.value.EXIT_CODE == ExitCode.USAGE

    def test_an_empty_index_prints_the_empty_message(self, tmp_path: Path) -> None:
        self.project(tmp_path, [], {})
        flow, stream = self.flow(tmp_path)
        assert run(flow.check()) == ExitCode.SUCCESS
        assert "No rules in the index. Add one with hscaffold rule new." in stream.getvalue()

    def test_a_pattern_rule_with_good_examples_succeeds(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1"], {})
        self.write(tmp_path / "examples/broken.txt", "this is forbidden\n")
        self.write(tmp_path / "examples/clean.txt", "this is fine\n")
        self.rule_file(tmp_path, "RULE-1", "forbidden", "examples/broken.txt", "examples/clean.txt")
        flow, stream = self.flow(tmp_path)
        assert run(flow.check()) == ExitCode.SUCCESS
        assert "FAIL" not in stream.getvalue()

    def test_a_broken_example_with_no_forbidden_text_fails_naming_the_rule(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1"], {})
        self.write(tmp_path / "examples/broken.txt", "nothing wrong here\n")
        self.write(tmp_path / "examples/clean.txt", "this is fine\n")
        self.rule_file(tmp_path, "RULE-1", "forbidden", "examples/broken.txt", "examples/clean.txt")
        flow, stream = self.flow(tmp_path)
        assert run(flow.check()) == ExitCode.FAILURE
        output = " ".join(stream.getvalue().split())
        assert "RULE-1" in output
        assert "broken example passes" in output

    def test_a_flagged_clean_example_fails_naming_its_file(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1"], {})
        self.write(tmp_path / "examples/broken.txt", "this is forbidden\n")
        self.write(tmp_path / "examples/clean.txt", "this is forbidden too\n")
        self.rule_file(tmp_path, "RULE-1", "forbidden", "examples/broken.txt", "examples/clean.txt")
        flow, stream = self.flow(tmp_path)
        assert run(flow.check()) == ExitCode.FAILURE
        output = " ".join(stream.getvalue().split())
        assert "clean example flagged" in output
        assert "examples/clean.txt" in output

    def test_a_rule_with_no_examples_asks_and_keeps_the_exit_code(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1"], {"RULE-1": [("test", "tests/test_a.py")]})
        flow, stream = self.flow(tmp_path)
        assert run(flow.check()) == ExitCode.SUCCESS
        output = " ".join(stream.getvalue().split())
        assert "ASK no examples, add them?" in output
        assert output.endswith("1 question.")

    def test_a_question_does_not_hide_a_failure(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1", "RULE-2"], {"RULE-1": [("test", "tests/test_a.py")]})
        flow, stream = self.flow(tmp_path)
        assert run(flow.check()) == ExitCode.FAILURE
        assert "FAIL unenforced" in " ".join(stream.getvalue().split())

    def cite_an_unknown_lesson(self, root: Path, rule_id: str) -> None:
        page = root / f".harness/rules/pages/{rule_id}.md"
        self.write(page, page.read_text(encoding="utf-8") + "\nSee L-99.\n")

    def test_a_project_with_no_lessons_page_and_no_citation_is_judged_as_before(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1"], {"RULE-1": [("test", "tests/test_a.py")]})
        flow, stream = self.flow(tmp_path)
        assert run(flow.check()) == ExitCode.SUCCESS
        output = " ".join(stream.getvalue().split())
        assert "All 1 rules are enforced and within the budget." in output
        assert "Lesson" not in output
        assert not (tmp_path / "docs/tickets/LESSONS.md").exists()

    def test_a_rule_page_that_cites_an_unknown_lesson_fails(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1"], {"RULE-1": [("test", "tests/test_a.py")]})
        self.cite_an_unknown_lesson(tmp_path, "RULE-1")
        flow, stream = self.flow(tmp_path)
        assert run(flow.check()) == ExitCode.FAILURE
        output = stream.getvalue()
        line = "Lesson  .harness/rules/pages/RULE-1.md: lesson citation unknown: L-99  FAIL"
        assert line in output.splitlines()
        assert "1 findings in rules, 0 in the index" in " ".join(output.split())

    def test_a_lessons_page_with_an_id_used_twice_fails(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1"], {"RULE-1": [("test", "tests/test_a.py")]})
        icon = DocumentIcons().icon("not-started")
        section = (
            f'### <a id="l-01"></a>{icon} L-01: A gap\n\n- **Status:** {icon} Open\n- **Seen:** A.\n'
            "- **What happened:** B.\n- **Cause:** C.\n- **Fix:** None yet.\n"
        )
        heading = f"## {DocumentIcons().icon('contents')} Lessons"
        page = f"# Harness lessons\n\n{heading}\n\n{section}\n{section}"
        self.write(tmp_path / "docs/tickets/LESSONS.md", page)
        flow, stream = self.flow(tmp_path)
        assert run(flow.check()) == ExitCode.FAILURE
        assert "Lesson  docs/tickets/LESSONS.md: lesson id repeated: L-01  FAIL" in stream.getvalue().splitlines()

    def test_an_empty_index_with_an_unknown_citation_prints_the_failed_line(self, tmp_path: Path) -> None:
        self.project(tmp_path, [], {})
        self.write(tmp_path / "agents/reviewer.md", "See L-99.\n")
        flow, stream = self.flow(tmp_path)
        assert run(flow.check()) == ExitCode.FAILURE
        output = " ".join(stream.getvalue().split())
        assert "Lesson agents/reviewer.md: lesson citation unknown: L-99 FAIL" in output
        assert "1 findings in rules, 0 in the index" in output

    def test_only_one_rule_reports_no_lesson_findings(self, tmp_path: Path) -> None:
        self.project(tmp_path, ["RULE-1"], {"RULE-1": [("test", "tests/test_a.py")]})
        self.cite_an_unknown_lesson(tmp_path, "RULE-1")
        flow, stream = self.flow(tmp_path)
        assert run(flow.check(only="RULE-1")) == ExitCode.SUCCESS
        assert "Lesson" not in stream.getvalue()
