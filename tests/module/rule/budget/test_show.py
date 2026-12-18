from __future__ import annotations

import io
from pathlib import Path
from typing import List, Optional, Tuple

from hscaffold.model.core.config.rule.budget.config import RuleBudgetConfig
from hscaffold.model.module.rule.budget.file.file import BudgetFile
from hscaffold.model.module.rule.budget.measure.measure import BudgetMeasure
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.module.rule.budget.budget import RuleBudget
from tests.module.rule.budget.helpers import INDEX, console, lines


class TestShow:
    def shown(
        self,
        files: List[BudgetFile],
        limits: Optional[RuleBudgetConfig] = None,
        findings: Optional[List[RuleFinding]] = None,
    ) -> Tuple[List[str], io.StringIO]:
        out, stream = console()
        measure = BudgetMeasure(
            files=files, index_path=INDEX, limits=limits or RuleBudgetConfig(), findings=findings or []
        )
        RuleBudget(Path("."), console=out).show(measure)
        return lines(stream), stream

    def test_the_exact_lines_of_a_passing_project(self) -> None:
        shown, _ = self.shown([BudgetFile(path=INDEX, size_bytes=9000), BudgetFile(path="CLAUDE.md", size_bytes=31000)])
        assert shown == [
            "Budget bytes loaded by every session",
            "index 9,000 / 12,000 (default) ok",
            "all loaded files 40,000 / 48,500 (default) ok",
        ]

    def test_default_appears_only_on_a_default_limit(self) -> None:
        limits = RuleBudgetConfig.model_validate({"session-bytes": 60000, "reason": "Large."})
        shown, _ = self.shown([BudgetFile(path=INDEX, size_bytes=9000)], limits)
        assert "index 9,000 / 12,000 (default) ok" in shown
        assert "all loaded files 9,000 / 60,000 ok" in shown

    def test_the_reason_line_appears_only_with_a_reason(self) -> None:
        limits = RuleBudgetConfig.model_validate({"session-bytes": 60000, "reason": "Large."})
        with_reason, _ = self.shown([BudgetFile(path=INDEX, size_bytes=1)], limits)
        without, _ = self.shown([BudgetFile(path=INDEX, size_bytes=1)])
        assert "reason Large." in with_reason
        assert not any(line.startswith("reason") for line in without)

    def test_the_three_largest_files_show_only_when_a_limit_is_exceeded(self) -> None:
        files = [BudgetFile(path=f"f{n}.md", size_bytes=n * 100) for n in range(1, 6)]
        passing, _ = self.shown(files)
        assert "largest files" not in passing
        limits = RuleBudgetConfig.model_validate({"session-bytes": 1000, "reason": "Small."})
        finding = RuleFinding(kind=FindingKind.BUDGET_SESSION_EXCEEDED, subject="1,500 bytes, the limit is 1,000")
        failing, _ = self.shown(files, limits, [finding])
        assert "all loaded files 1,500 / 1,000 FAIL" in failing
        position = failing.index("largest files")
        assert failing[position + 1 :] == ["f5.md 500", "f4.md 400", "f3.md 300"]

    def test_an_index_over_its_limit_is_marked_fail(self) -> None:
        finding = RuleFinding(
            kind=FindingKind.BUDGET_INDEX_EXCEEDED, file=INDEX, subject="13,000 bytes, the limit is 12,000"
        )
        shown, _ = self.shown([BudgetFile(path=INDEX, size_bytes=13000)], findings=[finding])
        assert "index 13,000 / 12,000 (default) FAIL" in shown

    def test_a_raised_limit_without_a_reason_prints_its_line(self) -> None:
        finding = RuleFinding(
            kind=FindingKind.BUDGET_REASON_MISSING, subject="rules.budget.reason", file="harness.yaml"
        )
        shown, _ = self.shown(
            [BudgetFile(path=INDEX, size_bytes=1)], RuleBudgetConfig.model_validate({"session-bytes": 60000}), [finding]
        )
        assert "raised without rules.budget.reason FAIL" in shown

    def test_the_missing_and_unreadable_lines(self) -> None:
        findings = [
            RuleFinding(kind=FindingKind.BUDGET_FILE_MISSING, subject="CLAUDE.md", file="CLAUDE.md"),
            RuleFinding(kind=FindingKind.BUDGET_FILE_UNREADABLE, subject="not UTF-8 text", file="AGENTS.md"),
        ]
        shown, _ = self.shown([BudgetFile(path=INDEX, size_bytes=1)], findings=findings)
        assert "missing CLAUDE.md FAIL" in shown
        assert "unreadable AGENTS.md: not UTF-8 text FAIL" in shown

    def test_no_colour_code_is_printed(self) -> None:
        _, stream = self.shown([BudgetFile(path=INDEX, size_bytes=1)])
        assert "\x1b" not in stream.getvalue()
