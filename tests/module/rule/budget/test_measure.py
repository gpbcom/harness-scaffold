from __future__ import annotations

import time
from pathlib import Path
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.model.module.rule.budget.measure.measure import BudgetMeasure
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.module.rule.budget.budget import RuleBudget
from tests.module.rule.budget.helpers import INDEX, loaded, project, snapshot, write_bytes


class TestMeasure:
    def measure(self, root: Path) -> BudgetMeasure:
        flow = RuleBudget(root)
        config = flow.harness()
        return flow.measure(config, flow.settings(config))

    def kinds(self, root: Path) -> List[FindingKind]:
        return [finding.kind for finding in self.measure(root).findings]

    def full(self, root: Path, budget: Optional[Dict[str, JsonValue]] = None) -> None:
        project(root, budget=budget)
        loaded(root)

    def test_a_project_under_both_limits_has_no_finding(self, tmp_path: Path) -> None:
        self.full(tmp_path)
        measure = self.measure(tmp_path)
        assert measure.findings == []
        assert measure.passed is True
        assert measure.session_bytes == 600
        assert measure.index_bytes == 100

    def test_a_page_of_sixty_thousand_bytes_changes_nothing(self, tmp_path: Path) -> None:
        self.full(tmp_path)
        before = self.measure(tmp_path).session_bytes
        write_bytes(tmp_path / ".harness/rules/pages/RULE-1.md", 60000)
        measure = self.measure(tmp_path)
        assert measure.session_bytes == before
        assert measure.passed is True

    def test_a_total_one_byte_over_gives_session_exceeded(self, tmp_path: Path) -> None:
        self.full(tmp_path, {"session-bytes": 599, "reason": "A test."})
        measure = self.measure(tmp_path)
        assert [finding.kind for finding in measure.findings] == [FindingKind.BUDGET_SESSION_EXCEEDED]
        assert measure.findings[0].file is None
        assert measure.findings[0].subject == "600 bytes, the limit is 599"
        assert measure.findings[0].rule_id is None

    def test_a_total_exactly_at_the_limit_passes(self, tmp_path: Path) -> None:
        self.full(tmp_path, {"session-bytes": 600, "reason": "A test."})
        assert self.measure(tmp_path).passed is True

    def test_an_index_over_its_limit_gives_index_exceeded_naming_the_index(self, tmp_path: Path) -> None:
        project(tmp_path)
        loaded(tmp_path, 12001)
        measure = self.measure(tmp_path)
        assert [finding.kind for finding in measure.findings] == [FindingKind.BUDGET_INDEX_EXCEEDED]
        assert measure.findings[0].file == INDEX
        assert measure.findings[0].subject == "12,001 bytes, the limit is 12,000"

    def test_the_same_text_with_crlf_and_with_lf_gives_the_same_size(self, tmp_path: Path) -> None:
        (tmp_path / "lf.md").write_bytes(b"one\ntwo\nthree\n")
        (tmp_path / "crlf.md").write_bytes(b"one\r\ntwo\r\nthree\r\n")
        flow = RuleBudget(tmp_path)
        assert flow.size_bytes(tmp_path / "crlf.md") == flow.size_bytes(tmp_path / "lf.md")

    def test_an_accented_letter_counts_as_two_bytes(self, tmp_path: Path) -> None:
        (tmp_path / "a.md").write_bytes("é".encode())
        assert RuleBudget(tmp_path).size_bytes(tmp_path / "a.md") == 2

    def test_a_file_that_is_not_utf_8_cannot_be_sized(self, tmp_path: Path) -> None:
        (tmp_path / "a.md").write_bytes(b"\x80\x81\x82")
        with pytest.raises(SETextFileUnreadable):
            RuleBudget(tmp_path).size_bytes(tmp_path / "a.md")

    def test_a_deleted_claude_md_gives_file_missing_and_the_others_are_still_measured(self, tmp_path: Path) -> None:
        self.full(tmp_path)
        (tmp_path / "CLAUDE.md").unlink()
        measure = self.measure(tmp_path)
        assert [finding.kind for finding in measure.findings] == [FindingKind.BUDGET_FILE_MISSING]
        assert measure.findings[0].subject == "CLAUDE.md"
        assert measure.findings[0].file == "CLAUDE.md"
        assert [file.path for file in measure.files] == [INDEX, ".claude/rules/index.md"]
        assert measure.session_bytes == 400

    def test_a_file_that_is_not_utf_8_gives_file_unreadable_with_the_reason(self, tmp_path: Path) -> None:
        self.full(tmp_path)
        (tmp_path / "CLAUDE.md").write_bytes(b"\x80\x81\x82")
        measure = self.measure(tmp_path)
        assert [finding.kind for finding in measure.findings] == [FindingKind.BUDGET_FILE_UNREADABLE]
        assert measure.findings[0].file == "CLAUDE.md"
        assert measure.findings[0].subject == "not UTF-8 text"
        assert "CLAUDE.md" not in [file.path for file in measure.files]

    def test_raised_limits_with_a_reason_pass(self, tmp_path: Path) -> None:
        self.full(tmp_path, {"session-bytes": 60000, "index-bytes": 20000, "reason": "A large project."})
        assert self.measure(tmp_path).findings == []

    def test_raised_limits_without_a_reason_give_reason_missing(self, tmp_path: Path) -> None:
        self.full(tmp_path, {"session-bytes": 60000})
        measure = self.measure(tmp_path)
        assert [finding.kind for finding in measure.findings] == [FindingKind.BUDGET_REASON_MISSING]
        assert measure.findings[0].subject == "rules.budget.reason"
        assert measure.findings[0].file == "harness.yaml"

    def test_one_measure_takes_under_one_second(self, tmp_path: Path) -> None:
        self.full(tmp_path)
        start = time.perf_counter()
        self.measure(tmp_path)
        assert time.perf_counter() - start < 1.0

    def test_no_file_is_changed(self, tmp_path: Path) -> None:
        self.full(tmp_path)
        before = snapshot(tmp_path)
        self.measure(tmp_path)
        assert snapshot(tmp_path) == before
