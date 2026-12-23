from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState
from hscaffold.model.engine.orchestrator.run.progress.agent.line.line import ProgressAgentLine
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot import exception as snapshot_exception
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.exception import (
    SEInvalidRunSnapshotException,
    SERunSnapshotIntegratedAboveTasks,
    SERunSnapshotInvalidAgents,
    SERunSnapshotInvalidElapsed,
    SERunSnapshotInvalidIntegrated,
    SERunSnapshotInvalidTasks,
    SERunSnapshotInvalidTicketId,
    SERunSnapshotInvalidTitle,
    SERunSnapshotInvalidWave,
    SERunSnapshotInvalidWaves,
    SERunSnapshotWaveAboveWaves,
)
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot


def valid_data() -> Dict[str, JsonValue]:
    return {"ticket_id": "T5.05", "title": "Progress report", "wave": 1, "waves": 3}


def an_agent(task_id: str) -> Dict[str, JsonValue]:
    return {"task_id": task_id, "agent": "implementer", "state": "running", "doing": "Working."}


class TestRunSnapshot:
    def test_defaults(self) -> None:
        snapshot = RunSnapshot.model_validate(valid_data())

        assert snapshot.elapsed_s is None
        assert snapshot.agents == []
        assert snapshot.integrated == 0
        assert snapshot.tasks == 0

    def test_full_valid_construction(self) -> None:
        snapshot = RunSnapshot.model_validate(
            {
                "ticket_id": " T5.05 ",
                "title": " Progress report ",
                "wave": 2,
                "waves": 3,
                "elapsed_s": 90,
                "agents": [an_agent("K01")],
                "integrated": 2,
                "tasks": 5,
            }
        )

        assert snapshot.ticket_id == "T5.05"
        assert snapshot.title == "Progress report"
        assert snapshot.wave == 2
        assert snapshot.waves == 3
        assert snapshot.elapsed_s == 90.0
        assert isinstance(snapshot.elapsed_s, float)
        assert [agent.task_id for agent in snapshot.agents] == ["K01"]
        assert snapshot.integrated == 2
        assert snapshot.tasks == 5

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data["agents"] = None
        data["integrated"] = None
        data["tasks"] = None
        data["elapsed_s"] = None

        snapshot = RunSnapshot.model_validate(data)

        assert snapshot.agents == []
        assert snapshot.integrated == 0
        assert snapshot.tasks == 0
        assert snapshot.elapsed_s is None

    def test_agents_given_as_dicts_become_lines_in_the_same_order(self) -> None:
        line = ProgressAgentLine(task_id="K00", agent="planner", state=AgentLineState.WAITING, doing="Idle.")
        data = valid_data()
        data["agents"] = [an_agent("K02"), line.model_dump(mode="json"), an_agent("K01")]

        snapshot = RunSnapshot.model_validate(data)

        assert all(isinstance(agent, ProgressAgentLine) for agent in snapshot.agents)
        assert [agent.task_id for agent in snapshot.agents] == ["K02", "K00", "K01"]

    def test_equal_wave_and_waves_and_equal_integrated_and_tasks_are_accepted(self) -> None:
        snapshot = RunSnapshot(ticket_id="T5.05", title="Report", wave=3, waves=3, integrated=4, tasks=4)

        assert snapshot.wave == snapshot.waves
        assert snapshot.integrated == snapshot.tasks

    def test_a_bad_agent_item_is_refused(self) -> None:
        data = valid_data()
        data["agents"] = [an_agent("K01"), {"task_id": "K02"}]

        with pytest.raises(SERunSnapshotInvalidAgents):
            RunSnapshot.model_validate(data)

    def test_wave_above_waves_is_refused(self) -> None:
        data = valid_data()
        data["wave"] = 4

        with pytest.raises(SERunSnapshotWaveAboveWaves):
            RunSnapshot.model_validate(data)

    def test_integrated_above_tasks_is_refused(self) -> None:
        data = valid_data()
        data["integrated"] = 3
        data["tasks"] = 2

        with pytest.raises(SERunSnapshotIntegratedAboveTasks):
            RunSnapshot.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket_id", "", SERunSnapshotInvalidTicketId),
            ("ticket_id", "  ", SERunSnapshotInvalidTicketId),
            ("ticket_id", 5, SERunSnapshotInvalidTicketId),
            ("ticket_id", None, SERunSnapshotInvalidTicketId),
            ("title", "", SERunSnapshotInvalidTitle),
            ("title", 5, SERunSnapshotInvalidTitle),
            ("title", None, SERunSnapshotInvalidTitle),
            ("wave", 0, SERunSnapshotInvalidWave),
            ("wave", True, SERunSnapshotInvalidWave),
            ("wave", 1.5, SERunSnapshotInvalidWave),
            ("wave", None, SERunSnapshotInvalidWave),
            ("waves", 0, SERunSnapshotInvalidWaves),
            ("waves", True, SERunSnapshotInvalidWaves),
            ("waves", "3", SERunSnapshotInvalidWaves),
            ("waves", None, SERunSnapshotInvalidWaves),
            ("elapsed_s", -1, SERunSnapshotInvalidElapsed),
            ("elapsed_s", True, SERunSnapshotInvalidElapsed),
            ("elapsed_s", "12", SERunSnapshotInvalidElapsed),
            ("agents", "K01", SERunSnapshotInvalidAgents),
            ("agents", 5, SERunSnapshotInvalidAgents),
            ("agents", ["K01"], SERunSnapshotInvalidAgents),
            ("integrated", -1, SERunSnapshotInvalidIntegrated),
            ("integrated", True, SERunSnapshotInvalidIntegrated),
            ("integrated", 1.5, SERunSnapshotInvalidIntegrated),
            ("tasks", -1, SERunSnapshotInvalidTasks),
            ("tasks", False, SERunSnapshotInvalidTasks),
            ("tasks", "2", SERunSnapshotInvalidTasks),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            RunSnapshot.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SERunSnapshotIntegratedAboveTasks,
            SERunSnapshotInvalidAgents,
            SERunSnapshotInvalidElapsed,
            SERunSnapshotInvalidIntegrated,
            SERunSnapshotInvalidTasks,
            SERunSnapshotInvalidTicketId,
            SERunSnapshotInvalidTitle,
            SERunSnapshotInvalidWave,
            SERunSnapshotInvalidWaves,
            SERunSnapshotWaveAboveWaves,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRunSnapshotException)
        assert issubclass(SEInvalidRunSnapshotException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            RunSnapshot.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        snapshot = RunSnapshot.model_validate(valid_data())

        with pytest.raises(ValidationError):
            snapshot.wave = 2

    def test_round_trip(self) -> None:
        data = valid_data()
        data["agents"] = [an_agent("K01")]
        data["elapsed_s"] = 12.5
        data["tasks"] = 3
        snapshot = RunSnapshot.model_validate(data)

        assert RunSnapshot.model_validate(snapshot.model_dump(mode="json")) == snapshot

    def test_a_run_is_not_stopped_by_default(self) -> None:
        assert RunSnapshot.model_validate(valid_data()).stopped is False

    def test_a_stopped_run_is_kept(self) -> None:
        data = valid_data()
        data["stopped"] = True

        assert RunSnapshot.model_validate(data).stopped is True

    def test_a_stopped_flag_of_none_becomes_false(self) -> None:
        data = valid_data()
        data["stopped"] = None

        assert RunSnapshot.model_validate(data).stopped is False

    @pytest.mark.parametrize("value", [0, 1, "true", "", 1.0, []])
    def test_a_stopped_flag_that_is_not_a_bool_is_refused(self, value: JsonValue) -> None:
        data = valid_data()
        data["stopped"] = value

        with pytest.raises(snapshot_exception.SERunSnapshotInvalidStopped):
            RunSnapshot.model_validate(data)

    def test_the_stopped_exception_is_an_invalid_run_snapshot_exception(self) -> None:
        assert issubclass(snapshot_exception.SERunSnapshotInvalidStopped, SEInvalidRunSnapshotException)

    def test_the_stopped_flag_survives_a_round_trip(self) -> None:
        data = valid_data()
        data["stopped"] = True
        snapshot = RunSnapshot.model_validate(data)

        restored = RunSnapshot.model_validate(snapshot.model_dump(mode="json"))

        assert restored == snapshot
        assert restored.stopped is True
