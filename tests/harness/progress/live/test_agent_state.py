from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from bootstrap_harness.reports.progress.live.agent_state import AgentState
from bootstrap_harness.reports.progress.models.transcripts.agent_activity import AgentActivity

# The cases the deadlock of the workflow (deadlocked() of ticket-run.js) is held to as well.
DEADLOCK_CASES: List[Dict[str, JsonValue]] = json.loads(
    (Path(__file__).parent / "deadlock-cases.json").read_text(encoding="utf-8")
)["cases"]
NOW = 1_000_000.0
LIMIT = 10


def an_activity(
    turns: int = 1,
    last_row_at: Optional[float] = NOW - 10,
    pending_tool: str = "",
    pending_since: Optional[float] = None,
    pending_timeout_s: Optional[float] = None,
) -> AgentActivity:
    return AgentActivity(
        agent_type="worker",
        first_row_at=NOW - 100,
        last_row_at=last_row_at,
        turns=turns,
        pending_tool=pending_tool,
        pending_since=pending_since,
        pending_timeout_s=pending_timeout_s,
    )


def a_state(
    done: bool = False,
    failed: bool = False,
    blocked: bool = False,
    run_ended: bool = False,
    hand_stopped: bool = False,
    activity: Optional[AgentActivity] = None,
    limit: Optional[int] = LIMIT,
) -> str:
    return AgentState().state_of(
        done, failed, blocked, run_ended, hand_stopped, activity if activity else an_activity(), limit, NOW
    )


class TestAgentState:
    def test_the_constants_have_their_pinned_values(self) -> None:
        assert (AgentState.DONE, AgentState.WORKING, AgentState.BLOCKED, AgentState.FAILED) == ("✅", "🔄", "⛔", "❌")
        assert (AgentState.STOPPED, AgentState.CAPPED, AgentState.SILENT) == ("⏹️", "🧢", "🔇")
        assert AgentState.DEADLOCKED == "🪢"
        assert AgentState.SILENT_AFTER_S == 1200
        assert AgentState.CALL_TIMEOUT_DEFAULT_S == 600
        assert AgentState.CALL_TIMEOUT_MAX_S == 7200

    @pytest.mark.parametrize(
        ("flags", "turns", "expected"),
        [
            (dict(failed=True, done=True, blocked=True, run_ended=True, hand_stopped=True), LIMIT, AgentState.FAILED),
            (dict(failed=True), 1, AgentState.FAILED),
            (dict(done=True, blocked=True), LIMIT, AgentState.CAPPED),
            (dict(done=True), LIMIT, AgentState.CAPPED),
            (dict(done=True, blocked=True), 1, AgentState.BLOCKED),
            (dict(done=True), 1, AgentState.DONE),
            (dict(done=True, run_ended=True, hand_stopped=True), 1, AgentState.DONE),
            (dict(run_ended=True, hand_stopped=True), LIMIT, AgentState.STOPPED),
            (dict(run_ended=True, hand_stopped=True), 1, AgentState.STOPPED),
            (dict(run_ended=True), LIMIT, AgentState.FAILED),
            (dict(run_ended=True), 1, AgentState.FAILED),
            (dict(), LIMIT, AgentState.CAPPED),
            (dict(blocked=True), LIMIT, AgentState.CAPPED),
            (dict(), 1, AgentState.WORKING),
            (dict(blocked=True), 1, AgentState.WORKING),
        ],
        ids=[
            "failed beats everything",
            "failed alone",
            "a done capped blocked agent is capped",
            "a done capped agent is capped",
            "a done blocked agent is blocked",
            "a done agent is done",
            "a done agent of an ended run is done",
            "an ended run, stopped by hand and capped, is stopped",
            "an ended run, stopped by hand, is stopped",
            "an ended run, capped, is failed",
            "an ended run is failed",
            "a live capped agent is capped",
            "a live blocked capped agent is capped",
            "a live agent is working",
            "a blocked agent that is not done is working",
        ],
    )
    def test_the_state_follows_the_precedence_of_its_rules(
        self, flags: Dict[str, bool], turns: int, expected: str
    ) -> None:
        assert a_state(activity=an_activity(turns=turns), **flags) == expected

    def test_a_live_capped_agent_is_capped_even_within_its_call_deadline(self) -> None:
        activity = an_activity(turns=LIMIT, pending_tool="Bash", pending_since=NOW - 5)
        assert a_state(activity=activity) == AgentState.CAPPED

    def test_a_live_agent_without_a_limit_is_never_capped(self) -> None:
        assert a_state(activity=an_activity(turns=10_000), limit=None) == AgentState.WORKING

    @pytest.mark.parametrize(
        ("quiet_s", "expected"),
        [
            (AgentState.SILENT_AFTER_S + 1, AgentState.SILENT),
            (AgentState.SILENT_AFTER_S - 1, AgentState.WORKING),
        ],
        ids=["just over the silence threshold", "just under the silence threshold"],
    )
    def test_silence_starts_after_the_threshold(self, quiet_s: int, expected: str) -> None:
        assert a_state(activity=an_activity(last_row_at=NOW - quiet_s)) == expected

    def test_an_agent_with_no_row_is_working(self) -> None:
        assert a_state(activity=an_activity(last_row_at=None)) == AgentState.WORKING

    def test_a_pending_call_within_its_deadline_keeps_a_quiet_agent_working(self) -> None:
        quiet = NOW - AgentState.SILENT_AFTER_S - 100
        activity = an_activity(last_row_at=quiet, pending_tool="Bash", pending_since=quiet, pending_timeout_s=3000)
        assert a_state(activity=activity) == AgentState.WORKING

    def test_a_pending_call_past_its_deadline_leaves_a_quiet_agent_silent(self) -> None:
        quiet = NOW - AgentState.SILENT_AFTER_S - 100
        activity = an_activity(last_row_at=quiet, pending_tool="Bash", pending_since=quiet, pending_timeout_s=60)
        assert a_state(activity=activity) == AgentState.SILENT

    def test_a_call_exactly_at_its_deadline_is_still_working(self) -> None:
        since = NOW - 3000
        activity = an_activity(last_row_at=since, pending_tool="Bash", pending_since=since, pending_timeout_s=3000)
        assert a_state(activity=activity) == AgentState.WORKING

    @pytest.mark.parametrize(
        ("activity", "expected"),
        [
            (an_activity(), None),
            (an_activity(pending_tool="", pending_since=50.0, pending_timeout_s=5), None),
            (an_activity(pending_tool="Bash", pending_since=None), None),
            (an_activity(pending_tool="Bash", pending_since=100.0, pending_timeout_s=30), 130.0),
            (an_activity(pending_tool="Bash", pending_since=100.0), 100.0 + AgentState.CALL_TIMEOUT_DEFAULT_S),
            (an_activity(pending_tool="Bash", pending_since=100.0, pending_timeout_s=10**6), 100.0 + 7200),
        ],
        ids=[
            "no pending call",
            "an empty tool name",
            "no timestamp",
            "its own timeout",
            "the default timeout",
            "capped at the maximum",
        ],
    )
    def test_the_call_deadline(self, activity: AgentActivity, expected: Optional[float]) -> None:
        assert AgentState().call_deadline(activity) == expected

    def test_a_call_is_waited_on_as_long_as_the_bash_tool_s_longest_timeout(self) -> None:
        settings = Path(__file__).resolve().parents[4] / ".claude" / "settings.json"
        limit_ms = int(json.loads(settings.read_text(encoding="utf-8"))["env"]["BASH_MAX_TIMEOUT_MS"])
        since = NOW - 3700
        activity = an_activity(last_row_at=since, pending_tool="Bash", pending_since=since, pending_timeout_s=7200)
        assert limit_ms == AgentState.CALL_TIMEOUT_MAX_S * 1000
        assert a_state(activity=activity) == AgentState.WORKING

    @pytest.mark.parametrize(
        ("turns", "limit", "expected"),
        [(5, None, False), (LIMIT - 1, LIMIT, False), (LIMIT, LIMIT, True), (LIMIT + 1, LIMIT, True)],
        ids=["no limit", "under the limit", "at the limit", "over the limit"],
    )
    def test_capped_at_the_turn_limit(self, turns: int, limit: Optional[int], expected: bool) -> None:
        assert AgentState().capped(an_activity(turns=turns), limit) is expected

    @pytest.mark.parametrize("case", DEADLOCK_CASES, ids=[str(case["id"]) for case in DEADLOCK_CASES])
    def test_deadlocked_tasks_lie_on_a_cycle(self, case: Dict[str, JsonValue]) -> None:
        blocked, owners, expected = case["blocked"], case["owners"], case["deadlocked"]
        assert isinstance(blocked, dict)
        assert isinstance(owners, dict)
        assert isinstance(expected, list)
        files = {task: tuple(str(name) for name in names) for task, names in blocked.items() if isinstance(names, list)}
        owned = {name: str(task) for name, task in owners.items()}
        assert AgentState().deadlocked(files, owned) == {str(task) for task in expected}
