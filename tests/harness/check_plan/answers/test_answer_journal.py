from __future__ import annotations

# Standard library imports
import json
import os
import re
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from bootstrap_harness.plans.answers.answer_journal import AnswerJournal
from bootstrap_harness.plans.models.exceptions import SEPlanError


class TestAnswerJournal:
    def _journal(self, config: Path, main: Path, run: str, lines: List[str], moment: Optional[float] = None) -> Path:
        slug = re.sub(r"[^A-Za-z0-9]", "-", str(main.resolve()))
        folder = config / "projects" / slug / "session" / "subagents" / "workflows" / run
        folder.mkdir(parents=True, exist_ok=True)
        journal = folder / "journal.jsonl"
        journal.write_text("\n".join(lines) + "\n", encoding="utf-8")
        if moment is not None:
            os.utime(journal, (moment, moment))
        return journal

    def _started(self, key: str, label: str) -> str:
        return json.dumps({"type": "started", "key": key, "label": label, "agentId": "a1", "phase": "Plan"})

    def _result(self, key: str, result: JsonValue) -> str:
        return json.dumps({"type": "result", "key": key, "agentId": "a1", "result": result})

    @pytest.fixture
    def config(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        folder = tmp_path / "config"
        folder.mkdir()
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(folder))
        return folder

    @pytest.fixture
    def main(self, tmp_path: Path) -> Path:
        folder = tmp_path / "main"
        folder.mkdir()
        return folder

    def test_the_planner_result_of_the_ticket_is_returned(self, config: Path, main: Path) -> None:
        self._journal(config, main, "wf_1", [self._started("k1", "planner T9.01"), self._result("k1", {"tasks": [1]})])
        assert AnswerJournal().latest(main, "T9.01") == {"tasks": [1]}

    def test_the_fix_result_after_the_planner_is_returned(self, config: Path, main: Path) -> None:
        lines = [
            self._started("k1", "planner T9.01"),
            self._result("k1", {"round": 1}),
            self._started("k2", "planner fix T9.01"),
            self._result("k2", {"round": 2}),
        ]
        self._journal(config, main, "wf_1", lines)
        assert AnswerJournal().latest(main, "T9.01") == {"round": 2}

    def test_the_retry_answer_after_a_refused_planner_answer_is_returned(self, config: Path, main: Path) -> None:
        lines = [
            self._started("k1", "planner T9.01"),
            self._result("k1", {"round": 1}),
            self._started("k2", "planner answer T9.01"),
            self._result("k2", {"round": 2}),
        ]
        self._journal(config, main, "wf_1", lines)
        assert AnswerJournal().latest(main, "T9.01") == {"round": 2}

    def test_every_planner_label_of_the_workflow_is_accepted(self) -> None:
        workflow = Path(__file__).resolve().parents[4] / ".claude" / "workflows" / "ticket-plan.js"
        labels = re.findall(r"label: `(planner[^`]*)`", workflow.read_text(encoding="utf-8"))
        accepted = {label.format(ticket="${ID}") for label in AnswerJournal.LABELS}
        assert labels
        assert set(labels) <= accepted

    def test_the_last_result_in_file_order_wins(self, config: Path, main: Path) -> None:
        lines = [
            self._started("k2", "planner fix T9.01"),
            self._started("k1", "planner T9.01"),
            self._result("k2", {"round": 2}),
            self._result("k1", {"round": 1}),
        ]
        self._journal(config, main, "wf_1", lines)
        assert AnswerJournal().latest(main, "T9.01") == {"round": 1}

    def test_other_tickets_and_agents_are_ignored(self, config: Path, main: Path) -> None:
        lines = [
            self._started("k1", "planner T9.01"),
            self._result("k1", {"who": "right"}),
            self._started("k2", "planner T9.02"),
            self._result("k2", {"who": "other ticket"}),
            self._started("k3", "ticket-writer T9.01"),
            self._result("k3", {"who": "writer"}),
            self._started("k4", "planner T9.011"),
            self._result("k4", {"who": "longer id"}),
        ]
        self._journal(config, main, "wf_1", lines)
        assert AnswerJournal().latest(main, "T9.01") == {"who": "right"}

    def test_the_most_recently_modified_journal_wins(self, config: Path, main: Path) -> None:
        old = [self._started("k1", "planner T9.01"), self._result("k1", {"which": "old"})]
        new = [self._started("k1", "planner T9.01"), self._result("k1", {"which": "new"})]
        self._journal(config, main, "wf_a", new, moment=2_000_000_000)
        self._journal(config, main, "wf_b", old, moment=1_000_000_000)
        assert AnswerJournal().latest(main, "T9.01") == {"which": "new"}

    def test_a_newer_journal_without_the_answer_falls_back_to_an_older_one(self, config: Path, main: Path) -> None:
        answer = [self._started("k1", "planner T9.01"), self._result("k1", {"which": "old"})]
        other = [self._started("k1", "planner T9.02"), self._result("k1", {"which": "other"})]
        self._journal(config, main, "wf_a", other, moment=2_000_000_000)
        self._journal(config, main, "wf_b", answer, moment=1_000_000_000)
        assert AnswerJournal().latest(main, "T9.01") == {"which": "old"}

    def test_a_line_that_is_not_json_is_skipped(self, config: Path, main: Path) -> None:
        lines = [self._started("k1", "planner T9.01"), "not json {", self._result("k1", {"ok": True})]
        self._journal(config, main, "wf_1", lines)
        assert AnswerJournal().latest(main, "T9.01") == {"ok": True}

    @pytest.mark.parametrize("result", ["text", 3, ["a"], None])
    def test_a_result_that_is_not_an_object_is_skipped(self, config: Path, main: Path, result: JsonValue) -> None:
        lines = [
            self._started("k1", "planner T9.01"),
            self._result("k1", {"ok": True}),
            self._started("k2", "planner fix T9.01"),
            self._result("k2", result),
        ]
        self._journal(config, main, "wf_1", lines)
        assert AnswerJournal().latest(main, "T9.01") == {"ok": True}

    def test_no_journal_raises_a_plan_error(self, config: Path, main: Path) -> None:
        with pytest.raises(SEPlanError, match=r"No planner answer for T9\.01"):
            AnswerJournal().latest(main, "T9.01")

    def test_no_answer_for_the_ticket_raises_a_plan_error(self, config: Path, main: Path) -> None:
        lines = [self._started("k1", "planner T9.02"), self._result("k1", {"x": 1})]
        self._journal(config, main, "wf_1", lines)
        with pytest.raises(SEPlanError, match=r"No planner answer for T9\.01"):
            AnswerJournal().latest(main, "T9.01")

    def test_a_started_planner_without_a_result_raises_a_plan_error(self, config: Path, main: Path) -> None:
        self._journal(config, main, "wf_1", [self._started("k1", "planner T9.01")])
        with pytest.raises(SEPlanError):
            AnswerJournal().latest(main, "T9.01")
