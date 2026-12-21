from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import ClassVar, List, Set

# First-party imports
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.start.rule.done.done import DoneTickets
from tests.module.ticket.run.helpers import a_task, git


class TestDoneTickets:
    BRANCH: ClassVar[str] = "develop"

    def _repository(self, root: Path, subjects: List[str]) -> Path:
        root.mkdir(parents=True, exist_ok=True)
        git(root, "init", "-q", "-b", self.BRANCH)
        git(root, "config", "user.email", "test@example.com")
        git(root, "config", "user.name", "Test")
        for subject in subjects:
            git(root, "commit", "-q", "--allow-empty", "-m", subject)
        return root

    def _plan(self, root: Path, ticket: str, push: str = "") -> Path:
        plan = TicketPlanFile(root / DoneTickets.TICKETS_FOLDER / ticket)
        plan.write("Sample", [a_task("K01")])
        if push:
            lines = plan.path.read_text(encoding="utf-8").split("\n")
            lines.insert(1, f"**Push:** {push}")
            plan.path.write_text("\n".join(lines), encoding="utf-8")
        return plan.path

    def _with_origin(self, tmp_path: Path, origin_subjects: List[str], local_subjects: List[str]) -> Path:
        root = self._repository(tmp_path / "work", origin_subjects)
        git(tmp_path, "clone", "-q", "--bare", str(root), str(tmp_path / "origin.git"))
        git(root, "remote", "add", "origin", str(tmp_path / "origin.git"))
        git(root, "fetch", "-q", "origin")
        for subject in local_subjects:
            git(root, "commit", "-q", "--allow-empty", "-m", subject)
        return root

    def _done(self, root: Path) -> Set[str]:
        return asyncio.run(DoneTickets(root, self.BRANCH).done())

    def _merged(self, root: Path) -> Set[str]:
        return asyncio.run(DoneTickets(root, self.BRANCH).merged())

    def test_merged_reads_the_local_branch_when_there_is_no_origin(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path, ["T1.01: first", "T1.02: second", "Harness: other"])
        assert self._merged(root) == {"T1.01", "T1.02"}

    def test_merged_reads_origin_in_preference_to_the_local_branch(self, tmp_path: Path) -> None:
        root = self._with_origin(tmp_path, ["T1.01: first"], ["T1.02: local only"])
        assert self._merged(root) == {"T1.01"}

    def test_no_branch_at_all_gives_an_empty_set(self, tmp_path: Path) -> None:
        tmp_path.mkdir(exist_ok=True)
        git(tmp_path, "init", "-q", "-b", "other")
        assert self._merged(tmp_path) == set()

    def test_a_folder_that_is_no_checkout_gives_an_empty_set(self, tmp_path: Path) -> None:
        assert self._merged(tmp_path) == set()

    def test_finished_reads_the_approved_push_lines(self, tmp_path: Path) -> None:
        self._plan(tmp_path, "T1.01", "🟢 Approved")
        self._plan(tmp_path, "T1.02", "🟡 Awaiting code review")
        self._plan(tmp_path, "T1.03")
        assert DoneTickets(tmp_path, self.BRANCH).finished() == {"T1.01"}

    def test_finished_is_empty_without_a_tickets_folder(self, tmp_path: Path) -> None:
        assert DoneTickets(tmp_path, self.BRANCH).finished() == set()

    def test_an_unreadable_plan_is_skipped(self, tmp_path: Path) -> None:
        self._plan(tmp_path, "T1.01", "🟢 Approved")
        broken = tmp_path / DoneTickets.TICKETS_FOLDER / "T1.02"
        broken.mkdir(parents=True)
        (broken / "PLAN.md").write_bytes(b"\xff\xfe\x00\xd8 not utf-8 \xff")
        assert DoneTickets(tmp_path, self.BRANCH).finished() == {"T1.01"}

    def test_done_is_merged_or_finished(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path, ["T1.01: first"])
        self._plan(root, "T1.02", "🟢 Approved")
        self._plan(root, "T1.03", "🟡 Awaiting code review")
        assert self._done(root) == {"T1.01", "T1.02"}
