from __future__ import annotations

# Standard library imports
import json
import re
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.adoption.ticket.enums import CarrySource, CarryStage
from hscaffold.model.module.adoption.ticket.task.task import CarriedTask
from hscaffold.module.adoption.ticket.exception import SECarryUnreadableError
from hscaffold.module.adoption.ticket.source.source import TicketSourceReader


class TestTicketSourceReader:
    APPROVED: ClassVar[str] = "**Plan:** 🟢 Approved"
    AWAITING: ClassVar[str] = "**Plan:** 🟡 Awaiting approval"
    REVIEW: ClassVar[str] = "**Push:** 🟡 Awaiting code review"
    PUSHED: ClassVar[str] = "**Push:** 🟢 Approved"
    PULL: ClassVar[str] = "https://github.com/acme/project/pull/12"
    FOLDERS: ClassVar[Dict[str, str]] = {
        "bootstrap": ".claude/scripts/bootstrap_harness",
        "erp": ".claude/scripts/erp_harness",
    }

    def _project(self, root: Path, harness: Tuple[str, ...] = ("bootstrap",)) -> Path:
        (root / ".git").mkdir(parents=True, exist_ok=True)
        for name in harness:
            (root / self.FOLDERS[name]).mkdir(parents=True)
        return root

    def _tasks(self) -> List[Dict[str, JsonValue]]:
        return [
            {
                "id": f"K0{number}",
                "title": f"Task {number}",
                "agent": "implementer",
                "depends_on": [],
                "files": [f"src/part_{number}.py"],
                "brief": f"Build part {number}.",
                "done_when": "The tests pass.",
                "interface": "None.",
                "changes": [],
            }
            for number in (1, 2, 3)
        ]

    def _plan(self, status: str, push: Optional[str] = None, block: Optional[str] = None) -> str:
        lines = ["# 🎫 T1.01: Add a thing", "", status, ""]
        if push is not None:
            lines += [push, ""]
        text = block if block is not None else json.dumps(self._tasks(), indent=2)
        lines += ["## Task graph", "", "```json", text, "```", ""]
        return "\n".join(lines)

    def _progress(self, events: Tuple[str, ...] = ()) -> str:
        lines = ["# 🎫 T1.01: Progress", "", "## 📆 Events", "", "| Time | Event | By | Result |", "|---|---|---|---|"]
        lines += [f"| 2027-01-01 10:00 | {event} | person | 🟢 |" for event in events]
        return "\n".join(lines) + "\n"

    def _ticket(
        self, root: Path, ticket: str = "T1.01", plan: Optional[str] = None, events: Tuple[str, ...] = ()
    ) -> Path:
        folder = root / "docs" / "tickets" / ticket
        folder.mkdir(parents=True)
        (folder / "TICKET.md").write_text(f"# 🎫 {ticket}: Add a thing\n\nBody.\n", encoding="utf-8")
        (folder / "PROGRESS.md").write_text(self._progress(events), encoding="utf-8")
        if plan is not None:
            (folder / "PLAN.md").write_text(plan, encoding="utf-8")
        return folder

    def _state(self, git_dir: Path, data: str, ticket: str = "T1.01") -> Path:
        path = git_dir / "erp" / ticket / "state.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
        return path

    def _assert_names(self, error: SECarryUnreadableError, name: str, line: Optional[int] = None) -> None:
        number = r"\d+" if line is None else str(line)
        assert name in error.message
        assert re.search(rf"(?:line\s+|\.(?:md|json):){number}\b", error.message), error.message

    @pytest.mark.parametrize(
        ("harness", "expected"),
        [
            (("bootstrap",), CarrySource.BOOTSTRAP),
            (("erp",), CarrySource.ERP),
            (("erp", "bootstrap"), CarrySource.BOOTSTRAP),
            ((), None),
        ],
    )
    def test_the_source_is_the_first_harness_folder_found(
        self, tmp_path: Path, harness: Tuple[str, ...], expected: Optional[CarrySource]
    ) -> None:
        reader = TicketSourceReader(self._project(tmp_path, harness))
        assert reader.source() == expected

    def test_the_open_tickets_are_sorted_and_other_entries_are_ignored(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        for ticket in ("T10.01", "T1.02", "T1.01", "notes", "P1"):
            self._ticket(root, ticket)
        (root / "docs" / "tickets" / "T2.01").mkdir()
        (root / "docs" / "tickets" / "LESSONS.md").write_text("# Lessons\n", encoding="utf-8")
        assert TicketSourceReader(root).open_tickets() == ["T1.01", "T1.02", "T10.01"]

    def test_there_are_no_open_tickets_without_a_ticket_folder(self, tmp_path: Path) -> None:
        assert TicketSourceReader(self._project(tmp_path)).open_tickets() == []

    def test_the_plan_tasks_are_the_objects_of_the_json_block(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._ticket(root, plan=self._plan(self.APPROVED))
        tasks = TicketSourceReader(root).plan_tasks("T1.01")
        assert all(isinstance(task, CarriedTask) for task in tasks)
        assert [{entry.key: entry.value for entry in task.entries} for task in tasks] == self._tasks()

    def test_a_plan_task_keeps_the_order_of_its_keys_and_the_unknown_ones(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        block = json.dumps([{"title": "Task 1", "id": "K01", "wave": 2, "extra": {"note": None}}])
        self._ticket(root, plan=self._plan(self.APPROVED, block=block))
        (task,) = TicketSourceReader(root).plan_tasks("T1.01")
        assert [(entry.key, entry.value) for entry in task.entries] == [
            ("title", "Task 1"),
            ("id", "K01"),
            ("wave", 2),
            ("extra", {"note": None}),
        ]

    def test_a_ticket_without_a_plan_has_no_tasks(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._ticket(root)
        assert TicketSourceReader(root).plan_tasks("T1.01") == []

    @pytest.mark.parametrize(
        ("plan_status", "push", "integrated", "events", "stage", "command"),
        [
            (None, None, [], (), CarryStage.NOT_PLANNED, "hscaffold ticket plan T1.01"),
            (AWAITING, None, [], (), CarryStage.AWAITING_APPROVAL, "hscaffold ticket approve T1.01"),
            (APPROVED, None, [], (), CarryStage.APPROVED, "hscaffold ticket run T1.01"),
            (APPROVED, None, ["K01"], (), CarryStage.STOPPED, "hscaffold ticket run T1.01"),
            (APPROVED, REVIEW, ["K01", "K02", "K03"], (), CarryStage.CODE_REVIEW, "hscaffold ticket diff T1.01"),
            (APPROVED, PUSHED, ["K01", "K02", "K03"], (), CarryStage.PUSH_APPROVED, "hscaffold ticket run T1.01"),
            (
                APPROVED,
                PUSHED,
                ["K01", "K02", "K03"],
                (f"Pull request {PULL} opened",),
                CarryStage.PULL_REQUEST,
                "none, the pull request merges as it is",
            ),
        ],
    )
    def test_each_state_maps_to_its_stage_and_next_command(
        self,
        tmp_path: Path,
        plan_status: Optional[str],
        push: Optional[str],
        integrated: List[str],
        events: Tuple[str, ...],
        stage: CarryStage,
        command: str,
    ) -> None:
        root = self._project(tmp_path)
        plan = None if plan_status is None else self._plan(plan_status, push)
        self._ticket(root, plan=plan, events=events)
        if integrated:
            self._state(root / ".git", json.dumps({"paths": ["src"], "integrated": integrated}))
        ticket = TicketSourceReader(root).read("T1.01")
        assert ticket.stage == stage
        assert ticket.next_command == command
        assert ticket.integrated == integrated
        assert ticket.tasks == (0 if plan is None else 3)

    def test_an_approved_plan_with_an_empty_integrated_list_has_not_started(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._ticket(root, plan=self._plan(self.APPROVED))
        self._state(root / ".git", json.dumps({"paths": ["src"], "integrated": []}))
        assert TicketSourceReader(root).read("T1.01").stage == CarryStage.APPROVED

    @pytest.mark.parametrize("source", ["bootstrap", "erp"])
    def test_a_ticket_is_read_with_its_title_folder_and_source(self, tmp_path: Path, source: str) -> None:
        root = self._project(tmp_path, (source,))
        self._ticket(root)
        ticket = TicketSourceReader(root).read("T1.01")
        assert ticket.ticket == "T1.01"
        assert ticket.source == CarrySource(source)
        assert ticket.title == "Add a thing"
        assert ticket.folder == "docs/tickets/T1.01"
        assert ticket.pull_request is None
        assert ticket.carried is False

    def test_the_own_files_are_the_paths_of_the_run_state(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._ticket(root, plan=self._plan(self.APPROVED))
        paths = ["docs/tickets/T1.01", "src/part_1.py"]
        self._state(root / ".git", json.dumps({"paths": paths, "integrated": ["K01"]}))
        assert TicketSourceReader(root).read("T1.01").own_files == paths

    @pytest.mark.parametrize("state", [None, '{"integrated": []}'])
    def test_the_own_files_default_to_the_ticket_folder(self, tmp_path: Path, state: Optional[str]) -> None:
        root = self._project(tmp_path)
        self._ticket(root, plan=self._plan(self.APPROVED))
        if state is not None:
            self._state(root / ".git", state)
        assert TicketSourceReader(root).read("T1.01").own_files == ["docs/tickets/T1.01"]

    def test_the_pull_request_is_the_address_its_event_names(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._ticket(root, plan=self._plan(self.APPROVED, self.PUSHED), events=(f"Pull request {self.PULL} opened",))
        assert TicketSourceReader(root).read("T1.01").pull_request == self.PULL

    @pytest.mark.parametrize(("source", "carried"), [("bootstrap", True), ("erp", False)])
    def test_a_ticket_is_carried_once_its_source_has_the_carry_event(
        self, tmp_path: Path, source: str, carried: bool
    ) -> None:
        root = self._project(tmp_path)
        self._ticket(root, plan=self._plan(self.APPROVED), events=(f"Carried over from the {source} harness",))
        assert TicketSourceReader(root).read("T1.01").carried is carried

    def test_every_open_ticket_is_read_in_order(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._ticket(root, "T1.02", plan=self._plan(self.AWAITING))
        self._ticket(root, "T1.01")
        tickets = TicketSourceReader(root).read_all()
        assert [(ticket.ticket, ticket.stage) for ticket in tickets] == [
            ("T1.01", CarryStage.NOT_PLANNED),
            ("T1.02", CarryStage.AWAITING_APPROVAL),
        ]

    def test_reading_every_ticket_stops_at_the_first_unreadable_one(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._ticket(root, "T1.01")
        self._ticket(root, "T1.02", plan=self._plan(self.APPROVED, block="[{"))
        self._ticket(root, "T1.03", plan=self._plan(self.APPROVED, block="[{"))
        with pytest.raises(SECarryUnreadableError) as caught:
            TicketSourceReader(root).read_all()
        assert "T1.02" in caught.value.message
        assert "T1.03" not in caught.value.message

    def test_a_broken_json_block_is_refused_at_its_line_in_the_plan(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        plan = self._plan(self.APPROVED, block='[\n  {"id": "K01",,\n]')
        self._ticket(root, plan=plan)
        line = plan.split("\n").index('  {"id": "K01",,') + 1
        with pytest.raises(SECarryUnreadableError) as caught:
            TicketSourceReader(root).read("T1.01")
        self._assert_names(caught.value, "PLAN.md", line)

    def test_a_plan_with_two_json_blocks_is_refused(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._ticket(root, plan=self._plan(self.APPROVED) + "\n```json\n[]\n```\n")
        with pytest.raises(SECarryUnreadableError) as caught:
            TicketSourceReader(root).read("T1.01")
        self._assert_names(caught.value, "PLAN.md")

    @pytest.mark.parametrize("block", ['{"id": "K01"}', '["K01"]'])
    def test_a_json_block_that_is_not_a_list_of_objects_is_refused(self, tmp_path: Path, block: str) -> None:
        root = self._project(tmp_path)
        self._ticket(root, plan=self._plan(self.APPROVED, block=block))
        with pytest.raises(SECarryUnreadableError) as caught:
            TicketSourceReader(root).plan_tasks("T1.01")
        self._assert_names(caught.value, "PLAN.md")

    def test_a_plan_without_a_json_block_is_refused_at_line_one(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._ticket(root, plan=f"# 🎫 T1.01: Add a thing\n\n{self.APPROVED}\n")
        with pytest.raises(SECarryUnreadableError) as caught:
            TicketSourceReader(root).plan_tasks("T1.01")
        self._assert_names(caught.value, "PLAN.md", 1)

    def test_an_unrecognised_push_line_is_refused_at_its_line(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._ticket(root, plan=self._plan(self.APPROVED, "**Push:** 🔴 Rejected"))
        with pytest.raises(SECarryUnreadableError) as caught:
            TicketSourceReader(root).read("T1.01")
        self._assert_names(caught.value, "PLAN.md", 5)

    def test_a_plan_without_a_status_line_is_refused(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._ticket(root, plan=self._plan("No status here."))
        with pytest.raises(SECarryUnreadableError) as caught:
            TicketSourceReader(root).read("T1.01")
        self._assert_names(caught.value, "PLAN.md")

    @pytest.mark.parametrize(
        ("state", "line"),
        [('{\n  "integrated": [,\n}', 2), ('["K01"]', 1), ('{"integrated": "K01"}', 1)],
    )
    def test_an_invalid_run_state_is_refused(self, tmp_path: Path, state: str, line: int) -> None:
        root = self._project(tmp_path)
        self._ticket(root, plan=self._plan(self.APPROVED))
        self._state(root / ".git", state)
        with pytest.raises(SECarryUnreadableError) as caught:
            TicketSourceReader(root).read("T1.01")
        self._assert_names(caught.value, "state.json", line)

    @pytest.mark.parametrize("name", ["TICKET.md", "PLAN.md", "PROGRESS.md"])
    def test_a_file_that_is_not_text_is_refused(self, tmp_path: Path, name: str) -> None:
        root = self._project(tmp_path)
        folder = self._ticket(root, plan=self._plan(self.APPROVED))
        (folder / name).write_bytes(b"\xff\xfe\x00")
        with pytest.raises(SECarryUnreadableError) as caught:
            TicketSourceReader(root).read("T1.01")
        self._assert_names(caught.value, name)

    def test_a_missing_ticket_page_is_refused_at_line_one(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        (self._ticket(root) / "TICKET.md").unlink()
        with pytest.raises(SECarryUnreadableError) as caught:
            TicketSourceReader(root).read("T1.01")
        self._assert_names(caught.value, "TICKET.md", 1)

    def test_a_ticket_page_without_a_title_is_refused(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        (self._ticket(root) / "TICKET.md").write_text("No heading.\n", encoding="utf-8")
        with pytest.raises(SECarryUnreadableError) as caught:
            TicketSourceReader(root).read("T1.01")
        self._assert_names(caught.value, "TICKET.md", 1)

    def test_the_git_folder_of_a_plain_project_is_its_own(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        assert TicketSourceReader(root).git_dir == root.resolve() / ".git"

    @pytest.mark.parametrize("linked", [True, False])
    def test_the_git_folder_of_a_git_file_is_followed_to_the_common_one(self, tmp_path: Path, linked: bool) -> None:
        common = tmp_path / "main" / ".git"
        own = common / "worktrees" / "work"
        own.mkdir(parents=True)
        if linked:
            (own / "commondir").write_text("../..\n", encoding="utf-8")
        root = tmp_path / "work"
        root.mkdir()
        (root / ".git").write_text(f"gitdir: {own}\n", encoding="utf-8")
        (root / self.FOLDERS["bootstrap"]).mkdir(parents=True)
        expected = common if linked else own
        self._ticket(root, plan=self._plan(self.APPROVED))
        self._state(expected, json.dumps({"integrated": ["K01"]}))
        reader = TicketSourceReader(root)
        assert reader.git_dir.resolve() == expected.resolve()
        assert reader.read("T1.01").stage == CarryStage.STOPPED

    def test_a_given_git_folder_is_used(self, tmp_path: Path) -> None:
        root = self._project(tmp_path / "project")
        self._ticket(root, plan=self._plan(self.APPROVED))
        self._state(tmp_path / "elsewhere", json.dumps({"integrated": ["K01"]}))
        reader = TicketSourceReader(root, git_dir=tmp_path / "elsewhere")
        assert reader.read("T1.01").integrated == ["K01"]
