from __future__ import annotations

import io
import json
from asyncio import run
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.module.rule.check.check import RuleCheck


class TestBudget:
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
    PAGE: ClassVar[str] = '# <a id="rule-1"></a>RULE-1: Title\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'
    TITLE: ClassVar[str] = "Budget bytes loaded by every session"
    INDEX: ClassVar[str] = ".harness/rules/index.md"
    CLAUDE_INDEX: ClassVar[str] = ".claude/rules/index.md"

    @staticmethod
    def write(path: Path, content: bytes) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    def project(
        self,
        root: Path,
        budget: str = "",
        claude: Optional[bytes] = b"# Demo\n",
        page: str = PAGE,
    ) -> None:
        self.write(root / "harness.yaml", (self.HARNESS + budget).encode("utf-8"))
        line = '- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **Title.** A statement.\n'
        self.write(root / self.INDEX, ("# Rules\n\n" + line).encode("utf-8"))
        self.write(root / ".harness/rules/pages/RULE-1.md", page.encode("utf-8"))
        registry = {"RULE-1": [{"kind": "test", "path": "tests/test_a.py", "what": "Proves it."}]}
        self.write(root / ".harness/rules/enforcement.json", json.dumps({"rules": registry}).encode("utf-8"))
        self.write(root / "tests/test_a.py", b"x\n")
        self.write(root / "examples/broken.txt", b"forbidden\n")
        self.write(root / "examples/clean.txt", b"fine\n")
        rule = {
            "id": "RULE-1",
            "examples": {"broken": "examples/broken.txt", "clean": "examples/clean.txt"},
            "enforcers": [{"kind": "pattern", "pattern": "forbidden", "what": "No forbidden text."}],
        }
        self.write(root / ".harness/rules/pages/RULE-1.yaml", yaml.safe_dump(rule).encode("utf-8"))
        self.write(root / self.CLAUDE_INDEX, b"# Rules\n")
        if claude is not None:
            self.write(root / "CLAUDE.md", claude)

    @staticmethod
    def limits(session: Optional[int] = None, index: Optional[int] = None, reason: Optional[str] = None) -> str:
        lines = ["rules:", "  budget:"]
        if session is not None:
            lines.append(f"    session-bytes: {session}")
        if index is not None:
            lines.append(f"    index-bytes: {index}")
        if reason is not None:
            lines.append(f"    reason: {reason}")
        return "\n".join(lines) + "\n"

    @staticmethod
    def size(root: Path, relative: str) -> int:
        return len((root / relative).read_bytes())

    def check(self, root: Path, only: Optional[str] = None) -> Tuple[ExitCode, List[str]]:
        stream = io.StringIO()
        probe = ModeProbe(
            environment={"NO_COLOR": "1", "COLUMNS": "200"}, stdout=stream, stdin=io.StringIO(""), non_interactive=True
        )
        code = run(RuleCheck(root, console=TerminalConsole(probe=probe)).check(only=only))
        lines = [" ".join(line.split()) for line in stream.getvalue().splitlines() if line.strip()]
        return code, lines

    def test_a_project_under_both_limits_succeeds_and_prints_the_total_and_the_index(self, tmp_path: Path) -> None:
        self.project(tmp_path)
        index = self.size(tmp_path, self.INDEX)
        total = index + self.size(tmp_path, "CLAUDE.md") + self.size(tmp_path, self.CLAUDE_INDEX)
        code, lines = self.check(tmp_path)
        assert code == ExitCode.SUCCESS
        assert self.TITLE in lines
        assert f"index {index:,} / 12,000 (default) ok" in lines
        assert f"all loaded files {total:,} / 48,500 (default) ok" in lines
        assert lines[-1] == "All 1 rules are enforced and within the budget."

    def test_the_budget_comes_after_the_rules_table_and_before_the_last_line(self, tmp_path: Path) -> None:
        self.project(tmp_path)
        _, lines = self.check(tmp_path)
        row = next(i for i, line in enumerate(lines) if line.startswith("RULE-1 "))
        assert row < lines.index(self.TITLE) < len(lines) - 1

    def test_a_rule_page_of_60000_bytes_does_not_exceed_the_budget(self, tmp_path: Path) -> None:
        self.project(tmp_path, page=self.PAGE + "x" * 60000 + "\n")
        assert len((tmp_path / ".harness/rules/pages/RULE-1.md").read_bytes()) > 60000
        code, lines = self.check(tmp_path)
        assert code == ExitCode.SUCCESS
        assert "FAIL" not in " ".join(lines)

    def test_an_instruction_file_over_the_total_fails_and_names_the_largest_files(self, tmp_path: Path) -> None:
        self.project(tmp_path, budget=self.limits(session=500), claude=b"x" * 599 + b"\n")
        code, lines = self.check(tmp_path)
        assert code == ExitCode.FAILURE
        assert f"all loaded files {self.size(tmp_path, '.harness/rules/index.md') + 600 + 8:,} / 500 FAIL" in lines
        after = lines[lines.index("largest files") + 1 :]
        assert after[0] == "CLAUDE.md 600"
        assert f".harness/rules/index.md {self.size(tmp_path, self.INDEX)}" in after
        assert f"{self.CLAUDE_INDEX} 8" in after
        assert lines[-1] == "0 findings in rules, 0 in the index, 1 in the budget. Exit code 1."

    def test_an_index_over_its_limit_fails_and_names_the_index(self, tmp_path: Path) -> None:
        self.project(tmp_path, budget=self.limits(index=50))
        index = self.size(tmp_path, self.INDEX)
        assert index > 50
        code, lines = self.check(tmp_path)
        assert code == ExitCode.FAILURE
        assert f"index {index} / 50 FAIL" in lines
        assert f"{self.INDEX} {index}" in lines[lines.index("largest files") + 1 :]
        assert lines[-1] == "0 findings in rules, 0 in the index, 1 in the budget. Exit code 1."

    def test_crlf_line_ends_count_as_lf(self, tmp_path: Path) -> None:
        self.project(tmp_path)
        lf_total = self.size(tmp_path, self.INDEX) + 300 + self.size(tmp_path, self.CLAUDE_INDEX)
        self.project(tmp_path, budget=self.limits(session=lf_total + 10), claude=b"ab\r\n" * 100)
        code, lines = self.check(tmp_path)
        assert code == ExitCode.SUCCESS
        assert f"all loaded files {lf_total:,} / {lf_total + 10:,} ok" in lines

    def test_the_same_text_with_crlf_and_lf_gives_the_same_total(self, tmp_path: Path) -> None:
        text = "ab\n" * 100
        self.project(tmp_path / "lf", claude=text.encode("utf-8"))
        self.project(tmp_path / "crlf", claude=text.replace("\n", "\r\n").encode("utf-8"))
        assert self.check(tmp_path / "lf")[1] == self.check(tmp_path / "crlf")[1]

    def test_a_non_ascii_character_counts_as_its_utf8_bytes(self, tmp_path: Path) -> None:
        self.project(tmp_path, claude=("é" * 100 + "\n").encode("utf-8"))
        total = self.size(tmp_path, self.INDEX) + 201 + 8
        _, lines = self.check(tmp_path)
        assert f"all loaded files {total:,} / 48,500 (default) ok" in lines

    def test_a_raised_budget_with_a_reason_passes_and_prints_the_reason(self, tmp_path: Path) -> None:
        self.project(tmp_path, budget=self.limits(session=60000, reason="Long instructions, agreed by the lead."))
        code, lines = self.check(tmp_path)
        assert code == ExitCode.SUCCESS
        assert "reason Long instructions, agreed by the lead." in lines
        assert any(line.startswith("all loaded files") and "/ 60,000 ok" in line for line in lines)

    def test_a_raised_budget_with_no_reason_fails(self, tmp_path: Path) -> None:
        self.project(tmp_path, budget=self.limits(session=60000))
        code, lines = self.check(tmp_path)
        assert code == ExitCode.FAILURE
        assert "raised without rules.budget.reason FAIL" in lines

    def test_no_budget_set_prints_that_the_default_applies(self, tmp_path: Path) -> None:
        self.project(tmp_path)
        _, lines = self.check(tmp_path)
        assert sum("(default)" in line for line in lines) == 2
        assert not any(line.startswith("reason") for line in lines)

    def test_a_missing_instruction_file_fails_and_is_named(self, tmp_path: Path) -> None:
        self.project(tmp_path, claude=None)
        code, lines = self.check(tmp_path)
        assert code == ExitCode.FAILURE
        assert "missing CLAUDE.md FAIL" in lines
        assert lines[-1] == "0 findings in rules, 0 in the index, 1 in the budget. Exit code 1."

    def test_an_unreadable_instruction_file_fails_with_its_reason(self, tmp_path: Path) -> None:
        self.project(tmp_path, claude=b"\xff\xff\xff")
        code, lines = self.check(tmp_path)
        assert code == ExitCode.FAILURE
        assert "unreadable CLAUDE.md: not UTF-8 text FAIL" in lines

    def test_only_measures_no_budget(self, tmp_path: Path) -> None:
        self.project(tmp_path, claude=None)
        code, lines = self.check(tmp_path, only="RULE-1")
        assert code == ExitCode.SUCCESS
        assert self.TITLE not in lines
        assert lines[-1] == "All 1 rules are enforced."
