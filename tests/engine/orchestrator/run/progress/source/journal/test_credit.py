from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Optional

import pytest

from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState
from tests.engine.orchestrator.run.progress.source.journal.helpers import (
    PATCH_NAME,
    START,
    a_begun_recorder,
    a_patch,
    a_source,
    end,
    start,
)


class TestJournalProgressSourceCredit:
    TASK_ID = "K02"

    @staticmethod
    def a_wait(reason: str, until: Optional[str] = None) -> Dict[str, str]:
        wait = {"task": TestJournalProgressSourceCredit.TASK_ID, "provider": "anthropic", "reason": reason}
        if until is not None:
            wait["until"] = until
        return wait

    @staticmethod
    def a_recorder_in_state(root: Path, state: JournalTaskState) -> JournalRecorder:
        clock = [START]
        recorder = a_begun_recorder(root, clock)
        if state == JournalTaskState.PENDING:
            return recorder
        task_id = TestJournalProgressSourceCredit.TASK_ID
        start(recorder, clock, 1, task_id)
        if state == JournalTaskState.HANDED_OFF:
            a_patch(recorder)
            end(recorder, clock, 2, task_id, state, handoff=PATCH_NAME)
        elif state != JournalTaskState.RUNNING:
            end(recorder, clock, 2, task_id, state)
        return recorder

    @staticmethod
    def hold_wait(recorder: JournalRecorder, wait: Dict[str, str]) -> None:
        journal = json.loads(recorder.location().read_text(encoding="utf-8"))
        (task,) = [entry for entry in journal["tasks"] if entry["id"] == TestJournalProgressSourceCredit.TASK_ID]
        task["credit-wait"] = wait
        recorder.location().write_text(json.dumps(journal), encoding="utf-8")

    @pytest.mark.parametrize("state", [JournalTaskState.PENDING, JournalTaskState.BLOCKED, JournalTaskState.HANDED_OFF])
    @pytest.mark.parametrize(
        ("reason", "until", "doing"),
        [
            ("requests-spent", None, "waiting for credit: anthropic, requests per minute spent"),
            ("tokens-spent", None, "waiting for credit: anthropic, tokens per minute spent"),
            (
                "rate-limited",
                "2026-12-03T09:31:05+00:00",
                "waiting for credit: anthropic, rate limited until 09:31:05 UTC",
            ),
        ],
    )
    def test_an_agent_waiting_for_credit_shows_its_provider_and_why(
        self, tmp_path: Path, state: JournalTaskState, reason: str, until: Optional[str], doing: str
    ) -> None:
        recorder = self.a_recorder_in_state(tmp_path, state)
        self.hold_wait(recorder, self.a_wait(reason, until))
        line = a_source(recorder).read().agents[1]
        assert (line.task_id, line.state, line.doing) == (self.TASK_ID, AgentLineState.WAITING, doing)

    def test_the_wait_of_one_agent_leaves_the_line_of_another_unchanged(self, tmp_path: Path) -> None:
        recorder = self.a_recorder_in_state(tmp_path, JournalTaskState.PENDING)
        self.hold_wait(recorder, self.a_wait("requests-spent"))
        other = a_source(recorder).read().agents[0]
        assert (other.task_id, other.state, other.doing) == ("K01", AgentLineState.WAITING, "waiting")

    @pytest.mark.parametrize("state", [JournalTaskState.PENDING, JournalTaskState.BLOCKED, JournalTaskState.HANDED_OFF])
    def test_a_task_with_no_credit_wait_still_shows_waiting(self, tmp_path: Path, state: JournalTaskState) -> None:
        line = a_source(self.a_recorder_in_state(tmp_path, state)).read().agents[1]
        assert (line.task_id, line.state, line.doing) == (self.TASK_ID, AgentLineState.WAITING, "waiting")

    @pytest.mark.parametrize(
        ("state", "line_state", "doing"),
        [
            (JournalTaskState.RUNNING, AgentLineState.RUNNING, "Write two"),
            (JournalTaskState.FAILED, AgentLineState.FAILED, "failed"),
        ],
    )
    def test_a_running_or_failed_task_ignores_an_old_credit_wait(
        self, tmp_path: Path, state: JournalTaskState, line_state: AgentLineState, doing: str
    ) -> None:
        recorder = self.a_recorder_in_state(tmp_path, state)
        self.hold_wait(recorder, self.a_wait("tokens-spent"))
        line = a_source(recorder).read().agents[1]
        assert (line.task_id, line.state, line.doing) == (self.TASK_ID, line_state, doing)
