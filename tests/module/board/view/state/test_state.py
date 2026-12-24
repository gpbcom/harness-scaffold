from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.cache.entry.entry import CacheEntry
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.view.state.state import BoardStates
from hscaffold.module.board.view.state.state import TicketStateReader
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.start.rule.done.done import DoneTickets
from hscaffold.module.ticket.start.rule.record.record import TicketRunRecord
from tests.module.ticket.run.helpers import a_task, git


class TestTicketStateReader:
    BRANCH: ClassVar[str] = "develop"
    TICKET: ClassVar[str] = "T1.02"
    PREREQUISITE: ClassVar[str] = "T1.01"

    def _repository(self, root: Path, subjects: Optional[List[str]] = None, branch: str = "develop") -> Path:
        root.mkdir(parents=True, exist_ok=True)
        git(root, "init", "-q", "-b", branch)
        git(root, "config", "user.email", "test@example.com")
        git(root, "config", "user.name", "Test")
        git(root, "config", "commit.gpgsign", "false")
        for subject in ["Start", *(subjects or [])]:
            git(root, "commit", "-q", "--allow-empty", "-m", subject)
        return root

    def _config(self, branch: str = "develop") -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "plain", "development-branch": branch},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _plan(self, root: Path, ticket: str, push: str = "") -> None:
        plan = TicketPlanFile(root / TicketStateReader.TICKETS_FOLDER / ticket)
        plan.write("Sample", [a_task("K01")])
        if push:
            lines = plan.path.read_text(encoding="utf-8").split("\n")
            lines.insert(1, f"**Push:** {push}")
            plan.path.write_text("\n".join(lines), encoding="utf-8")

    def _run(self, root: Path, ticket: str, integrated: bool) -> None:
        pending = asyncio.run(HandoffFile(root, ticket).folder())
        recorder = JournalRecorder(pending.parent.parent.parent, ticket)
        recorder.begin(
            [f"{TicketStateReader.TICKETS_FOLDER}/{ticket}/"],
            [{"id": "K01", "title": "One", "brief": "Build K01."}],
        )
        if integrated:
            recorder.task_started("K01")
            recorder.task_ended("K01", JournalTaskState.HANDED_OFF, handoff="K01.patch")
            recorder.task_integrated("K01")

    def _ticket(self, roadmap_id: str, blocked_by: Optional[List[str]] = None) -> BoardRecord:
        return BoardRecord(
            roadmap_id=roadmap_id,
            kind=BoardItemKind.TICKET,
            title=f"Title of {roadmap_id}",
            parent="E1.1",
            blocked_by=blocked_by or [],
        )

    def _cache(self, roadmap_id: str, column: Optional[TicketState]) -> BoardCache:
        return BoardCache(entries=[CacheEntry(roadmap_id=roadmap_id, column=column)])

    def _states(self, root: Path, records: List[BoardRecord], cache: Optional[BoardCache] = None) -> BoardStates:
        reader = TicketStateReader(root, self._config())
        return asyncio.run(reader.states(records, cache or BoardCache()))

    def _columns(self, states: BoardStates) -> List[Tuple[str, Optional[TicketState]]]:
        return [(roadmap_id, states.state_of(roadmap_id)) for roadmap_id in states.ticket_ids()]

    def _state(self, root: Path, blocked_by: Optional[List[str]] = None) -> Optional[TicketState]:
        return self._states(root, [self._ticket(self.TICKET, blocked_by)]).state_of(self.TICKET)

    def test_the_tickets_folder_is_docs_tickets(self) -> None:
        assert TicketStateReader.TICKETS_FOLDER == "docs/tickets"

    def test_a_ticket_merged_on_the_development_branch_is_done(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path, [f"{self.TICKET}: deliver"])
        assert self._state(root) == TicketState.DONE

    def test_a_merged_ticket_is_done_whatever_its_folder_and_journal_say(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path, [f"{self.TICKET}: deliver"])
        self._plan(root, self.TICKET, "🟢 Approved")
        self._run(root, self.TICKET, integrated=True)
        assert self._state(root) == TicketState.DONE

    def test_the_development_branch_is_the_one_of_the_configuration(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path, [f"{self.TICKET}: deliver"], branch="trunk")
        reader = TicketStateReader(root, self._config("trunk"))
        states = asyncio.run(reader.states([self._ticket(self.TICKET)], BoardCache()))
        assert self._columns(states) == [(self.TICKET, TicketState.DONE)]

    def test_a_finished_ticket_not_yet_merged_is_in_review(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._plan(root, self.TICKET, "🟢 Approved")
        assert self._state(root) == TicketState.IN_REVIEW

    def test_a_ticket_whose_run_is_complete_is_in_review(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._plan(root, self.TICKET, "🟡 Awaiting code review")
        self._run(root, self.TICKET, integrated=True)
        assert self._state(root) == TicketState.IN_REVIEW

    def test_a_ticket_whose_run_has_started_is_running(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._plan(root, self.TICKET)
        self._run(root, self.TICKET, integrated=False)
        assert self._state(root) == TicketState.RUNNING

    def test_a_ticket_with_a_plan_and_no_run_is_planned(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._plan(root, self.TICKET)
        assert self._state(root) == TicketState.PLANNED

    def test_a_planned_ticket_stays_planned_when_its_prerequisite_is_not_done(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._plan(root, self.TICKET)
        assert self._state(root, [self.PREREQUISITE]) == TicketState.PLANNED

    def test_a_ticket_with_no_prerequisite_and_no_folder_is_ready(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        assert self._state(root) == TicketState.READY

    def test_a_ticket_whose_prerequisite_is_merged_is_ready(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path, [f"{self.PREREQUISITE}: deliver"])
        assert self._state(root, [self.PREREQUISITE]) == TicketState.READY

    def test_a_ticket_whose_prerequisite_is_finished_is_ready(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._plan(root, self.PREREQUISITE, "🟢 Approved")
        assert self._state(root, [self.PREREQUISITE]) == TicketState.READY

    def test_a_ticket_whose_prerequisite_is_not_done_stays_in_backlog(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._plan(root, self.PREREQUISITE, "🟡 Awaiting code review")
        assert self._state(root, [self.PREREQUISITE]) == TicketState.BACKLOG

    def test_every_prerequisite_must_be_done(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path, [f"{self.PREREQUISITE}: deliver"])
        assert self._state(root, [self.PREREQUISITE, "T1.03"]) == TicketState.BACKLOG

    @pytest.mark.parametrize("column", list(TicketState))
    def test_a_cached_column_wins_over_the_files(self, tmp_path: Path, column: TicketState) -> None:
        root = self._repository(tmp_path, [f"{self.TICKET}: deliver"])
        self._plan(root, self.TICKET)
        states = self._states(root, [self._ticket(self.TICKET)], self._cache(self.TICKET, column))
        assert self._columns(states) == [(self.TICKET, column)]

    def test_a_cache_entry_without_a_column_leaves_the_state_to_the_files(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._plan(root, self.TICKET)
        states = self._states(root, [self._ticket(self.TICKET)], self._cache(self.TICKET, None))
        assert self._columns(states) == [(self.TICKET, TicketState.PLANNED)]

    def test_every_ticket_gets_its_own_state(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path, [f"{self.PREREQUISITE}: deliver"])
        self._plan(root, self.TICKET)
        records = [
            self._ticket(self.PREREQUISITE),
            self._ticket(self.TICKET),
            self._ticket("T1.03", [self.PREREQUISITE]),
            self._ticket("T1.04", [self.TICKET]),
        ]
        assert self._columns(self._states(root, records)) == [
            (self.PREREQUISITE, TicketState.DONE),
            (self.TICKET, TicketState.PLANNED),
            ("T1.03", TicketState.READY),
            ("T1.04", TicketState.BACKLOG),
        ]

    def test_the_states_follow_the_order_of_the_records(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        records = [self._ticket("T1.03"), self._ticket(self.PREREQUISITE), self._ticket(self.TICKET)]
        assert self._states(root, records).ticket_ids() == ["T1.03", self.PREREQUISITE, self.TICKET]

    def test_phase_and_epic_records_are_left_out(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        records = [
            BoardRecord(roadmap_id="P1", kind=BoardItemKind.PHASE, title="Phase"),
            BoardRecord(roadmap_id="E1.1", kind=BoardItemKind.EPIC, title="Epic", parent="P1"),
            self._ticket(self.TICKET),
        ]
        states = self._states(root, records, self._cache("P1", TicketState.DONE))
        assert self._columns(states) == [(self.TICKET, TicketState.READY)]
        assert states.state_of("P1") is None
        assert states.state_of("E1.1") is None

    def test_the_done_tickets_and_run_record_given_are_the_ones_read(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path / "project")
        other = self._repository(tmp_path / "other", [f"{self.PREREQUISITE}: deliver"])
        self._run(other, self.TICKET, integrated=False)
        reader = TicketStateReader(
            root, self._config(), done=DoneTickets(other, self.BRANCH), record=TicketRunRecord(other)
        )
        records = [self._ticket(self.PREREQUISITE), self._ticket(self.TICKET)]
        states = asyncio.run(reader.states(records, BoardCache()))
        assert self._columns(states) == [(self.PREREQUISITE, TicketState.DONE), (self.TICKET, TicketState.RUNNING)]

    def test_reading_the_states_changes_no_file(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path, [f"{self.PREREQUISITE}: deliver"])
        self._plan(root, self.TICKET, "🟢 Approved")
        self._run(root, "T1.03", integrated=False)
        before = git(root, "status", "--porcelain", "--untracked-files=all")
        records = [self._ticket(self.PREREQUISITE), self._ticket(self.TICKET), self._ticket("T1.03")]
        self._states(root, [*records, self._ticket("T1.04")])
        assert git(root, "status", "--porcelain", "--untracked-files=all") == before
        assert not (root / TicketStateReader.TICKETS_FOLDER / "T1.04").exists()
