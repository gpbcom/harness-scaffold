from __future__ import annotations

from asyncio import run
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.rule.budget.measure.measure import BudgetMeasure
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.module.rule.budget.budget import RuleBudget
from hscaffold.module.rule.check.check import RuleCheck
from tests.module.rule.budget.helpers import INDEX, console, lines, project, write_bytes


class TestRuleBudgetCap:
    """The budget in force under the caps of the chosen tools (REQ-T13-13 criterion 4, BR-F7-02)."""

    @staticmethod
    def codex(root: Path, size: int = 40000, budget: Optional[Dict[str, JsonValue]] = None) -> None:
        project(root, ["codex"], budget)
        write_bytes(root / "AGENTS.md", size, b"a\n")
        write_bytes(root / ".codex/rules/hscaffold.rules", 0)

    @staticmethod
    def claude(root: Path, size: int = 40000) -> None:
        project(root, ["claude-code"])
        write_bytes(root / "CLAUDE.md", size, b"a\n")
        write_bytes(root / ".claude/rules/index.md", 0)

    @staticmethod
    def measured(root: Path) -> BudgetMeasure:
        out, _ = console()
        budget = RuleBudget(root, console=out)
        config = budget.harness()
        return budget.measure(config, budget.settings(config))

    @pytest.mark.parametrize(
        ("tools", "expected"),
        [
            (["codex"], [("codex", "AGENTS.md", 32768)]),
            (["claude-code", "codex"], [("codex", "AGENTS.md", 32768)]),
            (["claude-code"], []),
        ],
    )
    def test_only_a_chosen_tool_with_a_cap_gives_one(
        self, tmp_path: Path, tools: List[str], expected: List[Tuple[str, str, int]]
    ) -> None:
        project(tmp_path, tools)
        out, _ = console()
        budget = RuleBudget(tmp_path, console=out)
        caps = budget.caps(budget.harness())
        assert [(cap.tool, cap.path, cap.cap_bytes) for cap in caps] == expected

    @pytest.mark.parametrize(
        "budget",
        [None, {"session-bytes": 35000}, {"session-bytes": 60000, "reason": "Large."}],
    )
    def test_a_rule_set_over_the_cap_of_codex_is_refused_with_one_cap_finding(
        self, tmp_path: Path, budget: Optional[Dict[str, JsonValue]]
    ) -> None:
        self.codex(tmp_path, budget=budget)
        findings = self.measured(tmp_path).findings
        assert [(finding.kind, finding.file, finding.subject) for finding in findings] == [
            (FindingKind.BUDGET_CAP_EXCEEDED, "AGENTS.md", "40,000 bytes, the cap of codex is 32,768")
        ]

    @pytest.mark.parametrize(("size", "kinds"), [(32768, []), (32769, ["budget-cap-exceeded"])])
    def test_the_cap_itself_is_accepted_and_one_byte_more_is_not(
        self, tmp_path: Path, size: int, kinds: List[str]
    ) -> None:
        self.codex(tmp_path, size)
        assert [finding.kind.value for finding in self.measured(tmp_path).findings] == kinds

    def test_the_report_fails_and_nothing_is_cut(self, tmp_path: Path) -> None:
        self.codex(tmp_path)
        before = (tmp_path / "AGENTS.md").read_bytes()
        out, stream = console()
        assert RuleBudget(tmp_path, console=out).report() == ExitCode.FAILURE
        assert lines(stream)[-1] == "1 finding in the budget. Exit code 1."
        assert (tmp_path / "AGENTS.md").read_bytes() == before
        assert len(before) == 40000

    def test_the_same_bytes_with_claude_code_only_are_accepted(self, tmp_path: Path) -> None:
        self.claude(tmp_path)
        out, stream = console()
        budget = RuleBudget(tmp_path, console=out)
        assert budget.caps(budget.harness()) == []
        assert budget.report() == ExitCode.SUCCESS
        assert "all loaded files 40,000 / 48,500 (default) ok" in lines(stream)

    @pytest.mark.parametrize("session_bytes", [20000, 32768])
    def test_a_project_budget_no_higher_than_the_cap_gives_the_finding_of_the_budget(
        self, tmp_path: Path, session_bytes: int
    ) -> None:
        self.codex(tmp_path, budget={"session-bytes": session_bytes})
        findings = self.measured(tmp_path).findings
        assert [(finding.kind, finding.subject) for finding in findings] == [
            (FindingKind.BUDGET_SESSION_EXCEEDED, f"40,000 bytes, the limit is {session_bytes:,}")
        ]

    def test_show_names_the_cap_then_the_largest_files(self, tmp_path: Path) -> None:
        self.codex(tmp_path)
        out, stream = console()
        RuleBudget(tmp_path, console=out).show(self.measured(tmp_path))
        shown = lines(stream)
        total = shown.index("all loaded files 40,000 / 32,768 (cap of codex) FAIL")
        over = shown.index("over the cap AGENTS.md: 40,000 bytes, the cap of codex is 32,768 FAIL")
        largest = shown.index("largest files")
        assert total < over < largest
        assert shown[largest + 1] == "AGENTS.md 40,000"

    def test_rule_check_shows_the_same_refusal(self, tmp_path: Path) -> None:
        self.codex(tmp_path)
        assert not (tmp_path / INDEX).exists()
        out, stream = console()
        assert run(RuleCheck(tmp_path, console=out).check()) == ExitCode.FAILURE
        shown = lines(stream)
        assert "all loaded files 40,000 / 32,768 (cap of codex) FAIL" in shown
        assert "over the cap AGENTS.md: 40,000 bytes, the cap of codex is 32,768 FAIL" in shown
        assert shown[-1] == "0 findings in rules, 0 in the index, 1 in the budget. Exit code 1."
