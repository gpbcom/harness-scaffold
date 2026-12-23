from __future__ import annotations

# Standard library imports
import logging
from datetime import UTC, datetime, timedelta
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.progress.state.state import AgentStateJudge
from hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence import AgentEvidence
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState
from hscaffold.model.engine.orchestrator.run.progress.agent.line.line import ProgressAgentLine
from hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence import RunEvidence
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot

NOW = datetime(2026, 1, 15, 12, 0, 0, tzinfo=UTC)


def ago(seconds: float) -> datetime:
    return NOW - timedelta(seconds=seconds)


def a_line(task_id: str = "K09", state: AgentLineState = AgentLineState.RUNNING) -> ProgressAgentLine:
    return ProgressAgentLine(
        task_id=task_id,
        agent="implementer",
        tier="mid",
        state=state,
        doing="running the tests",
        result="2 of 5 passing",
        tokens=8000,
    )


def a_snapshot(lines: List[ProgressAgentLine]) -> RunSnapshot:
    return RunSnapshot(ticket_id="T5.25", title="Agent states", wave=1, waves=3, agents=lines, tasks=4)


def a_judge(silent_after_s: Optional[int] = None) -> AgentStateJudge:
    return AgentStateJudge(silent_after_s=silent_after_s, now=lambda: NOW)


def judged_line(
    line: ProgressAgentLine,
    evidence: Optional[AgentEvidence],
    partners: Optional[List[str]] = None,
    live: bool = True,
    silent_after_s: Optional[int] = None,
) -> ProgressAgentLine:
    return a_judge(silent_after_s).state(line, evidence, partners or [], live, NOW)


def changed(line: ProgressAgentLine, state: AgentLineState, doing: str) -> ProgressAgentLine:
    return line.model_copy(update={"state": state, "doing": doing})


class TestAgentStateJudge:
    def test_the_default_silence_limit_is_300_seconds(self) -> None:
        assert AgentStateJudge.SILENT_AFTER_S == 300
        assert AgentStateJudge().silent_after_s == 300

    @pytest.mark.parametrize("call_timeout_s", [1200, 1000])
    def test_an_agent_in_a_long_call_within_its_timeout_stays_live(self, call_timeout_s: int) -> None:
        evidence = AgentEvidence(
            task_id="K09", last_row_at=ago(1000), call_started_at=ago(1000), call_timeout_s=call_timeout_s
        )
        assert judged_line(a_line(), evidence) == a_line()

    def test_an_agent_past_the_timeout_of_its_call_and_the_silence_limit_is_silent(self) -> None:
        evidence = AgentEvidence(task_id="K09", last_row_at=ago(1000), call_started_at=ago(1000), call_timeout_s=600)
        expected = changed(a_line(), AgentLineState.SILENT, "silent for 16 minutes")
        assert judged_line(a_line(), evidence) == expected

    def test_an_agent_past_the_timeout_of_its_call_with_a_recent_row_stays_live(self) -> None:
        evidence = AgentEvidence(task_id="K09", last_row_at=ago(10), call_started_at=ago(1000), call_timeout_s=600)
        assert judged_line(a_line(), evidence) == a_line()

    @pytest.mark.parametrize(
        ("silent_after_s", "row_age_s", "doing"),
        [
            (None, 301, "silent for 5 minutes"),
            (None, 360, "silent for 6 minutes"),
            (60, 61, "silent for 1 minute"),
            (60, 119, "silent for 1 minute"),
            (60, 120, "silent for 2 minutes"),
        ],
    )
    def test_an_agent_with_no_row_for_longer_than_the_limit_is_silent(
        self, silent_after_s: Optional[int], row_age_s: int, doing: str
    ) -> None:
        evidence = AgentEvidence(task_id="K09", last_row_at=ago(row_age_s))
        judged = judged_line(a_line(), evidence, silent_after_s=silent_after_s)
        assert judged == changed(a_line(), AgentLineState.SILENT, doing)

    @pytest.mark.parametrize(("silent_after_s", "row_age_s"), [(None, 300), (None, 0), (60, 60)])
    def test_an_agent_at_or_within_the_silence_limit_is_not_silent(
        self, silent_after_s: Optional[int], row_age_s: int
    ) -> None:
        evidence = AgentEvidence(task_id="K09", last_row_at=ago(row_age_s))
        assert judged_line(a_line(), evidence, silent_after_s=silent_after_s) == a_line()

    @pytest.mark.parametrize(
        ("silent_s", "text"),
        [(60.0, "silent for 1 minute"), (119.9, "silent for 1 minute"), (361.5, "silent for 6 minutes")],
    )
    def test_the_silence_is_told_in_whole_minutes(self, silent_s: float, text: str) -> None:
        assert a_judge().silent_text(silent_s) == text

    @pytest.mark.parametrize("state", [AgentLineState.RUNNING, AgentLineState.WAITING])
    @pytest.mark.parametrize("turns", [80, 81])
    def test_an_agent_that_reached_its_turn_limit_is_capped(self, state: AgentLineState, turns: int) -> None:
        line = a_line(state=state)
        evidence = AgentEvidence(task_id="K09", turns=turns, turn_limit=80)
        expected = changed(line, AgentLineState.CAPPED, f"capped, {turns} of 80 turns")
        assert judged_line(line, evidence) == expected

    @pytest.mark.parametrize(("turns", "turn_limit"), [(79, 80), (80, None), (None, 80)])
    def test_an_agent_below_or_without_a_known_turn_limit_is_unchanged(
        self, turns: Optional[int], turn_limit: Optional[int]
    ) -> None:
        evidence = AgentEvidence(task_id="K09", turns=turns, turn_limit=turn_limit)
        assert judged_line(a_line(), evidence) == a_line()

    @pytest.mark.parametrize(
        ("partners", "doing"),
        [(["K10"], "deadlocked with K10"), (["K10", "K11"], "deadlocked with K10, K11")],
    )
    def test_an_agent_with_partners_is_deadlocked_with_them(self, partners: List[str], doing: str) -> None:
        judged = judged_line(a_line(), None, partners=partners)
        assert judged == changed(a_line(), AgentLineState.DEADLOCKED, doing)

    def test_agents_that_block_each_other_are_deadlocked(self) -> None:
        lines = [a_line("K09"), a_line("K10", AgentLineState.WAITING)]
        evidence = RunEvidence(
            agents=[
                AgentEvidence(task_id="K09", blocked_by=["K10"]),
                AgentEvidence(task_id="K10", blocked_by=["K09"]),
            ]
        )
        judged = a_judge().judge(a_snapshot(lines), evidence)
        assert judged.agents == [
            changed(lines[0], AgentLineState.DEADLOCKED, "deadlocked with K10"),
            changed(lines[1], AgentLineState.DEADLOCKED, "deadlocked with K09"),
        ]
        assert judged.stopped is False

    def test_a_failed_agent_marks_that_agent_and_never_the_run(self) -> None:
        snapshot = a_snapshot([a_line("K09"), a_line("K10")])
        evidence = RunEvidence(agents=[AgentEvidence(task_id="K09", failed=True), AgentEvidence(task_id="K10")])
        judged = a_judge().judge(snapshot, evidence)
        assert judged.agents == [changed(a_line("K09"), AgentLineState.FAILED, "failed"), a_line("K10")]
        assert judged.stopped is False

    def test_a_run_that_is_not_live_is_stopped_and_so_are_its_running_agents(self) -> None:
        snapshot = a_snapshot([a_line("K09"), a_line("K10", AgentLineState.WAITING), a_line("K11")])
        evidence = RunEvidence(
            live=False,
            agents=[AgentEvidence(task_id="K09", call_started_at=ago(10), call_timeout_s=600)],
        )
        judged = a_judge().judge(snapshot, evidence)
        assert judged.stopped is True
        assert judged.agents == [
            changed(a_line("K09"), AgentLineState.STOPPED, "stopped"),
            a_line("K10", AgentLineState.WAITING),
            changed(a_line("K11"), AgentLineState.STOPPED, "stopped"),
        ]

    def test_a_waiting_agent_is_never_silent(self) -> None:
        line = a_line(state=AgentLineState.WAITING)
        evidence = AgentEvidence(task_id="K09", last_row_at=ago(100_000))
        assert judged_line(line, evidence) == line

    @pytest.mark.parametrize(
        ("failed", "turns", "partners", "live", "state", "doing"),
        [
            (True, 80, ["K10"], False, AgentLineState.FAILED, "failed"),
            (False, 80, ["K10"], False, AgentLineState.CAPPED, "capped, 80 of 80 turns"),
            (False, 1, ["K10"], False, AgentLineState.DEADLOCKED, "deadlocked with K10"),
            (False, 1, [], False, AgentLineState.STOPPED, "stopped"),
            (False, 1, [], True, AgentLineState.SILENT, "silent for 10 minutes"),
        ],
        ids=["failed", "capped", "deadlocked", "stopped", "silent"],
    )
    def test_the_states_take_precedence_in_one_order(
        self,
        failed: bool,
        turns: int,
        partners: List[str],
        live: bool,
        state: AgentLineState,
        doing: str,
    ) -> None:
        evidence = AgentEvidence(task_id="K09", failed=failed, turns=turns, turn_limit=80, last_row_at=ago(600))
        judged = judged_line(a_line(), evidence, partners=partners, live=live)
        assert judged == changed(a_line(), state, doing)

    def test_a_snapshot_judged_without_evidence_is_the_one_given(self) -> None:
        snapshot = a_snapshot([a_line("K09"), a_line("K10", AgentLineState.WAITING)])
        assert a_judge().judge(snapshot, None) == snapshot

    def test_evidence_that_shows_no_state_leaves_the_snapshot_as_given(self) -> None:
        snapshot = a_snapshot([a_line("K09"), a_line("K10", AgentLineState.WAITING), a_line("K11")])
        evidence = RunEvidence(
            agents=[
                AgentEvidence(task_id="K09", last_row_at=ago(5), turns=3, turn_limit=80, blocked_by=["K10"]),
                AgentEvidence(task_id="K10"),
            ]
        )
        assert a_judge().judge(snapshot, evidence) == snapshot

    def test_one_snapshot_is_judged_against_one_reading_of_the_clock(self) -> None:
        readings: List[datetime] = []

        def clock() -> datetime:
            readings.append(NOW)
            return NOW

        snapshot = a_snapshot([a_line("K09"), a_line("K10")])
        evidence = RunEvidence(agents=[AgentEvidence(task_id="K09", last_row_at=ago(301))])
        AgentStateJudge(now=clock).judge(snapshot, evidence)
        assert len(readings) == 1

    def test_a_judged_snapshot_is_logged_without_the_text_of_the_ticket(self, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        evidence = RunEvidence(agents=[AgentEvidence(task_id="K09", failed=True)])
        a_judge().judge(a_snapshot([a_line()]), evidence)
        assert any(record.levelno == logging.INFO for record in caplog.records)
        assert "Agent states" not in caplog.text
