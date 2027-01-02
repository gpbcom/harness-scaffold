from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.run.journal.resume.resume import JournalResumePlanner
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal
from hscaffold.model.module.adoption.ticket.carried.carried import CarriedTicket
from hscaffold.model.module.adoption.ticket.enums import CarrySource, CarryStage
from hscaffold.module.adoption.ticket.exception import SECarryPlanChangedError
from hscaffold.module.adoption.ticket.journal.journal import CarriedJournal


class TestCarriedJournal:
    TICKET: ClassVar[str] = "T9.99"
    IDS: ClassVar[List[str]] = ["K01", "K02", "K03", "K04", "K05"]
    WAVES: ClassVar[List[List[str]]] = [["K01", "K02"], ["K03", "K04"], ["K05"]]

    def _tasks(self) -> List[PlanTask]:
        return [
            PlanTask(
                id=task_id,
                title=f"Work {task_id}",
                agent="implementer",
                depends_on=[],
                files=[f"src/{task_id.lower()}.py"],
                brief=f"Do {task_id}.",
                done_when="It passes.",
            )
            for task_id in self.IDS
        ]

    def _ticket(
        self, stage: CarryStage, integrated: Optional[List[str]] = None, carried: bool = False
    ) -> CarriedTicket:
        return CarriedTicket(
            ticket=self.TICKET,
            source=CarrySource.BOOTSTRAP,
            stage=stage,
            title="A carried ticket",
            folder=f"docs/tickets/{self.TICKET}",
            tasks=len(self.IDS),
            integrated=integrated if integrated is not None else [],
            own_files=[f"src/{task_id.lower()}.py" for task_id in self.IDS],
            next_command=f"hscaffold ticket run {self.TICKET}",
            carried=carried,
        )

    def _journal(self, git_dir: Path) -> CarriedJournal:
        return CarriedJournal(git_dir, clock=lambda: datetime(2026, 12, 3, 9, 0, 0, tzinfo=UTC))

    def _saved(self, git_dir: Path) -> RunJournal:
        saved = JournalRecorder(git_dir, self.TICKET).journal()
        assert saved is not None
        return saved

    def _states(self, journal: RunJournal) -> List[JournalTaskState]:
        return [task.state for task in journal.tasks]

    @pytest.mark.parametrize(
        ("stage", "needed"),
        [
            (CarryStage.NOT_PLANNED, False),
            (CarryStage.AWAITING_APPROVAL, False),
            (CarryStage.APPROVED, False),
            (CarryStage.STOPPED, True),
            (CarryStage.CODE_REVIEW, True),
            (CarryStage.PUSH_APPROVED, True),
            (CarryStage.PULL_REQUEST, False),
        ],
    )
    def test_a_journal_is_needed_only_for_a_ticket_with_a_started_run(
        self, tmp_path: Path, stage: CarryStage, needed: bool
    ) -> None:
        assert self._journal(tmp_path).needed(self._ticket(stage)) is needed

    @pytest.mark.parametrize("stage", [CarryStage.STOPPED, CarryStage.CODE_REVIEW, CarryStage.PUSH_APPROVED])
    def test_a_ticket_already_carried_needs_no_journal(self, tmp_path: Path, stage: CarryStage) -> None:
        assert self._journal(tmp_path).needed(self._ticket(stage, carried=True)) is False

    def test_the_journal_is_in_the_ticket_folder_of_the_git_directory(self, tmp_path: Path) -> None:
        assert self._journal(tmp_path).location(self.TICKET) == tmp_path / "hscaffold" / self.TICKET / "state.json"

    @pytest.mark.parametrize(
        ("stage", "carried"),
        [
            (CarryStage.NOT_PLANNED, False),
            (CarryStage.APPROVED, False),
            (CarryStage.PULL_REQUEST, False),
            (CarryStage.STOPPED, True),
        ],
    )
    def test_nothing_is_written_when_no_journal_is_needed(
        self, tmp_path: Path, stage: CarryStage, carried: bool
    ) -> None:
        journal = self._journal(tmp_path)

        assert journal.write(self._ticket(stage, carried=carried), self._tasks()) is None
        assert not journal.location(self.TICKET).exists()

    def test_a_ticket_stopped_with_three_tasks_of_five_integrated_runs_only_the_two_others(
        self, tmp_path: Path
    ) -> None:
        ticket = self._ticket(CarryStage.STOPPED, integrated=["K01", "K02", "K03"])

        written = self._journal(tmp_path).write(ticket, self._tasks())

        assert written is not None
        assert written == self._saved(tmp_path)
        assert written.ticket == self.TICKET
        assert written.own_files == ticket.own_files
        assert self._states(written) == [JournalTaskState.INTEGRATED] * 3 + [JournalTaskState.PENDING] * 2
        assert JournalResumePlanner().remaining_waves(written, self.WAVES) == [["K04"], ["K05"]]

    def test_an_integrated_task_hands_off_the_ticket_folder_at_the_time_of_the_clock(self, tmp_path: Path) -> None:
        ticket = self._ticket(CarryStage.STOPPED, integrated=["K01"])

        written = self._journal(tmp_path).write(ticket, self._tasks())

        assert written is not None
        first = written.tasks[0]
        moment = datetime(2026, 12, 3, 9, 0, 0, tzinfo=UTC)
        assert (first.handoff, first.started, first.ended) == (ticket.folder, moment, moment)

    @pytest.mark.parametrize("stage", [CarryStage.CODE_REVIEW, CarryStage.PUSH_APPROVED])
    def test_a_ticket_past_its_run_has_every_task_integrated(self, tmp_path: Path, stage: CarryStage) -> None:
        written = self._journal(tmp_path).write(self._ticket(stage), self._tasks())

        assert written is not None
        assert written == self._saved(tmp_path)
        assert self._states(written) == [JournalTaskState.INTEGRATED] * 5
        assert JournalResumePlanner().remaining_waves(written, self.WAVES) == []

    def test_a_second_write_does_nothing(self, tmp_path: Path) -> None:
        ticket = self._ticket(CarryStage.STOPPED, integrated=["K01"])
        self._journal(tmp_path).write(ticket, self._tasks())
        location = self._journal(tmp_path).location(self.TICKET)
        before = location.read_bytes()

        assert self._journal(tmp_path).write(ticket, self._tasks()) is None
        assert location.read_bytes() == before

    def test_an_integrated_id_that_is_no_task_of_the_plan_is_refused_before_any_write(self, tmp_path: Path) -> None:
        ticket = self._ticket(CarryStage.STOPPED, integrated=["K01", "K09"])
        journal = self._journal(tmp_path)

        with pytest.raises(SECarryPlanChangedError) as raised:
            journal.write(ticket, self._tasks())

        message = str(raised.value)
        assert self.TICKET in message
        assert "K09" in message
        assert "integrated" in message
        assert not journal.location(self.TICKET).exists()

    def test_removing_deletes_the_journal_and_its_empty_folder(self, tmp_path: Path) -> None:
        journal = self._journal(tmp_path)
        journal.write(self._ticket(CarryStage.CODE_REVIEW), self._tasks())
        location = journal.location(self.TICKET)

        journal.remove(self.TICKET)

        assert not location.exists()
        assert not location.parent.exists()

    def test_removing_keeps_a_folder_that_holds_another_file(self, tmp_path: Path) -> None:
        journal = self._journal(tmp_path)
        journal.write(self._ticket(CarryStage.CODE_REVIEW), self._tasks())
        location = journal.location(self.TICKET)
        other = location.parent / "other.txt"
        other.write_text("kept", encoding="utf-8")

        journal.remove(self.TICKET)

        assert not location.exists()
        assert other.read_text(encoding="utf-8") == "kept"

    def test_removing_an_absent_journal_does_nothing(self, tmp_path: Path) -> None:
        journal = self._journal(tmp_path)

        journal.remove(self.TICKET)

        assert list(tmp_path.iterdir()) == []
