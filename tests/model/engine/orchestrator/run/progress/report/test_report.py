from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.reach.reach import TicketReach
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState
from hscaffold.model.engine.orchestrator.run.progress.agent.line.line import ProgressAgentLine
from hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading import MachineReading
from hscaffold.model.engine.orchestrator.run.progress.report.exception import (
    SEInvalidProgressReportException,
    SEProgressReportInvalidLimits,
    SEProgressReportInvalidMachine,
    SEProgressReportInvalidNumber,
    SEProgressReportInvalidReach,
    SEProgressReportInvalidSnapshot,
)
from hscaffold.model.engine.orchestrator.run.progress.report.report import ProgressReport
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot


def _line(task_id: str, state: AgentLineState) -> ProgressAgentLine:
    return ProgressAgentLine(task_id=task_id, agent="coder", state=state, doing="Writing the tests.")


def _snapshot(states: List[AgentLineState]) -> RunSnapshot:
    lines = [_line("K0" + str(index), state) for index, state in enumerate(states, start=1)]
    return RunSnapshot(ticket_id="T5.05", title="Progress", wave=1, waves=2, agents=lines, integrated=1, tasks=4)


def _machine() -> MachineReading:
    return MachineReading(cpu_percent=40.0, memory_used_bytes=4, memory_total_bytes=8)


def _reach() -> TicketReach:
    return TicketReach(ticket="T9.30", skill="tickets-run", address="https://example.org/pull/12")


def _data() -> Dict[str, JsonValue]:
    return {"number": 1, "machine": {"cpu_percent": 40.0}}


class TestProgressReport:
    def test_defaults(self) -> None:
        report = ProgressReport(number=1, machine=_machine())

        assert report.snapshot is None
        assert report.reach is None
        assert report.limits == OrchestratorConfig()
        assert report.number == 1
        assert report.machine == _machine()

    def test_full_valid_construction(self) -> None:
        snapshot = _snapshot([AgentLineState.RUNNING])
        limits = OrchestratorConfig.model_validate(
            {"max-agents": 3, "max-cpu-percent": 85, "max-memory-percent": 80, "report-interval-s": 120}
        )

        report = ProgressReport(number=7, snapshot=snapshot, machine=_machine(), limits=limits, reach=_reach())

        assert report.number == 7
        assert report.snapshot == snapshot
        assert report.machine == _machine()
        assert report.limits == limits
        assert report.limits.max_agents == 3
        assert report.reach == _reach()

    def test_none_becomes_the_default(self) -> None:
        report = ProgressReport.model_validate({**_data(), "snapshot": None, "limits": None, "reach": None})

        assert report.snapshot is None
        assert report.reach is None
        assert report.limits == OrchestratorConfig()

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("number", 0, SEProgressReportInvalidNumber),
            ("number", True, SEProgressReportInvalidNumber),
            ("machine", 5, SEProgressReportInvalidMachine),
            ("snapshot", {"ticket-id": "T5.05"}, SEProgressReportInvalidSnapshot),
            ("limits", 5, SEProgressReportInvalidLimits),
            ("limits", {"max-agents": 0}, SEProgressReportInvalidLimits),
            ("reach", 5, SEProgressReportInvalidReach),
            ("reach", "T9.30", SEProgressReportInvalidReach),
            ("reach", {"ticket": "T9.30"}, SEProgressReportInvalidReach),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = _data()
        data[field] = value

        with pytest.raises(exception):
            ProgressReport.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEProgressReportInvalidLimits,
            SEProgressReportInvalidMachine,
            SEProgressReportInvalidNumber,
            SEProgressReportInvalidReach,
            SEProgressReportInvalidSnapshot,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidProgressReportException)
        assert issubclass(SEInvalidProgressReportException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = _data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            ProgressReport.model_validate(data)

    def test_round_trip(self) -> None:
        report = ProgressReport(
            number=3, snapshot=_snapshot([AgentLineState.RUNNING]), machine=_machine(), reach=_reach()
        )

        dumped = report.model_dump(mode="json")

        assert "max-agents" in dumped["limits"]
        assert ProgressReport.model_validate(dumped) == report

    def test_a_machine_given_as_a_dict_is_validated(self) -> None:
        report = ProgressReport.model_validate(_data())

        assert report.machine.cpu_percent == 40.0

    def test_a_reach_given_as_a_dict_is_validated(self) -> None:
        report = ProgressReport.model_validate({**_data(), "reach": {"ticket": "T9.30", "skill": "tickets-run"}})

        assert report.reach == TicketReach(ticket="T9.30", skill="tickets-run")

    def test_a_report_cannot_be_changed_after_construction(self) -> None:
        report = ProgressReport(number=1, machine=_machine())

        with pytest.raises(ValidationError):
            report.number = 2

    def test_running_agents_counts_only_the_running_lines(self) -> None:
        states = [AgentLineState.RUNNING, AgentLineState.RUNNING, AgentLineState.WAITING, AgentLineState.RUNNING]
        report = ProgressReport(number=1, snapshot=_snapshot(states), machine=_machine())

        assert report.running_agents() == 3

    def test_running_agents_is_none_without_a_snapshot(self) -> None:
        report = ProgressReport(number=1, machine=_machine())

        assert report.running_agents() is None
