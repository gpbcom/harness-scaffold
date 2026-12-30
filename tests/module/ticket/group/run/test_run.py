from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.ticket.start.enums import StartPlace
from hscaffold.module.ticket.group.exception import SETicketGroupReferenceUnknown
from hscaffold.module.ticket.group.run.run import TicketGroupRun
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.push.approval.exception import SETicketPushAwaiting
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.finish.stand_in_host import StandInHost
from tests.module.ticket.group.helpers import approve_push
from tests.module.ticket.group.run.helpers import SLEEP_S, a_project, merge, overlapped, task_of
from tests.module.ticket.run.helpers import a_config, a_console, a_limit, git
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTicketGroupRun:
    def _slow(self, *ticket_ids: str) -> Dict[str, List[Dict[str, JsonValue]]]:
        return {task_of(ticket_id): [{"sleep-s": SLEEP_S}] for ticket_id in ticket_ids}

    def _group(
        self,
        tmp_path: Path,
        files: Dict[str, List[str]],
        refs: List[str],
        steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None,
        prerequisites: Optional[Dict[str, List[str]]] = None,
        unapproved: Optional[List[str]] = None,
    ) -> Tuple[Path, TicketGroupRun]:
        root, tasks = a_project(tmp_path, files, prerequisites, unapproved)
        HarnessConfigFile().write(a_config(), root / "harness.yaml")
        git(root, "commit", "-q", "-a", "-m", "No language, so the done check of a run needs no tool")
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks, steps)
        rule = StartRule(root, a_config(["python"]), a_limit())  # Python still says which files are mergeable.
        return root, TicketGroupRun(root, refs, adapter=adapter, limit=a_limit(), rule=rule)

    def test_two_tickets_on_the_same_source_file_are_never_running_together(self, tmp_path: Path) -> None:
        files = {
            "T1.01": ["src/a.py"],
            "T1.02": ["src/a.py"],
            "T1.03": ["src/c.py"],
            "T1.04": ["src/d.py"],
            "T1.05": ["src/e.py"],
        }
        _, run = self._group(tmp_path, files, list(files), self._slow(*files))
        asyncio.run(run.execute())
        assert {"T1.01", "T1.03", "T1.04", "T1.05"} <= set(run.started)
        assert not overlapped(run.timeline, "T1.01", "T1.02")

    def test_the_timeline_pairs_every_start_with_an_end(self, tmp_path: Path) -> None:
        files = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]}
        _, run = self._group(tmp_path, files, list(files))
        asyncio.run(run.execute())
        assert sorted(run.timeline) == [("end", "T1.01"), ("end", "T1.02"), ("start", "T1.01"), ("start", "T1.02")]
        assert run.exit_code == ExitCode.SUCCESS

    def test_two_tickets_sharing_only_pyproject_start_together_the_second_in_a_worktree(self, tmp_path: Path) -> None:
        files = {"T1.01": ["src/a.py", "pyproject.toml"], "T1.02": ["src/b.py", "pyproject.toml"]}
        root, run = self._group(tmp_path, files, list(files), self._slow(*files))
        asyncio.run(run.execute())
        assert run.started == ["T1.01", "T1.02"]
        assert run.places == {"T1.01": StartPlace.CHECKOUT, "T1.02": StartPlace.WORKTREE}
        assert overlapped(run.timeline, "T1.01", "T1.02")
        assert git(root, "branch", "--list", "feature/T1.02").strip() != ""

    def test_a_third_ticket_sharing_a_source_file_is_not_running_with_the_first(self, tmp_path: Path) -> None:
        files = {
            "T1.01": ["src/a.py", "pyproject.toml"],
            "T1.02": ["src/b.py", "pyproject.toml"],
            "T1.03": ["src/a.py"],
        }
        _, run = self._group(tmp_path, files, list(files), self._slow(*files))
        asyncio.run(run.execute())
        assert run.started[:2] == ["T1.01", "T1.02"]
        assert not overlapped(run.timeline, "T1.01", "T1.03")

    def test_a_ticket_whose_prerequisite_is_not_done_is_held_with_the_prerequisite_named(self, tmp_path: Path) -> None:
        files = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]}
        _, run = self._group(tmp_path, files, ["T1.02"], prerequisites={"T1.02": ["T1.01"]})
        asyncio.run(run.execute())
        assert run.started == []
        assert "T1.02" in run.held
        assert any("T1.01" in reason for reason in run.held["T1.02"])

    def test_a_held_ticket_starts_on_a_second_run_once_its_prerequisite_is_merged(self, tmp_path: Path) -> None:
        files = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]}
        root, first = self._group(tmp_path, files, ["T1.02"], prerequisites={"T1.02": ["T1.01"]})
        asyncio.run(first.execute())
        merge(root, "T1.01")
        adapter = StandInWorkerAdapter(tmp_path / "stand-in-again", root, [], None)
        second = TicketGroupRun(root, ["T1.02"], adapter=adapter, limit=a_limit())
        asyncio.run(second.execute())
        assert second.started == ["T1.02"]
        assert second.held == {}
        assert second.exit_code == ExitCode.SUCCESS

    def test_a_held_ticket_does_not_fail_the_run(self, tmp_path: Path) -> None:
        files = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]}
        _, run = self._group(tmp_path, files, ["T1.02"], prerequisites={"T1.02": ["T1.01"]})
        asyncio.run(run.execute())
        assert run.stopped == []
        assert run.exit_code == ExitCode.SUCCESS

    def test_a_done_ticket_is_left_out(self, tmp_path: Path) -> None:
        files = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]}
        root, tasks = a_project(tmp_path, files)
        merge(root, "T1.01")
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        run = TicketGroupRun(root, list(files), adapter=adapter, limit=a_limit())
        asyncio.run(run.execute())
        assert "T1.01" in run.left_out
        assert run.started == ["T1.02"]

    def test_a_second_run_starts_nothing_twice(self, tmp_path: Path) -> None:
        files = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]}
        root, first = self._group(tmp_path, files, list(files))
        asyncio.run(first.execute())
        adapter = StandInWorkerAdapter(tmp_path / "stand-in-again", root, [], None)
        second = TicketGroupRun(root, list(files), adapter=adapter, limit=a_limit())
        asyncio.run(second.execute())
        assert second.started == []
        assert sorted(second.left_out) == ["T1.01", "T1.02"]
        assert adapter.runs() == []

    def test_an_unknown_reference_raises_before_anything_starts(self, tmp_path: Path) -> None:
        files = {"T1.01": ["src/a.py"]}
        _, run = self._group(tmp_path, files, ["T1.01", "T9.99"])
        with pytest.raises(SETicketGroupReferenceUnknown):
            asyncio.run(run.execute())
        assert run.started == []
        assert run.timeline == []

    def test_a_ticket_whose_run_fails_is_stopped_and_the_others_go_on(self, tmp_path: Path) -> None:
        files = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]}
        failure: Dict[str, JsonValue] = {"answer": {"status": "failed", "problem": "It cannot be done."}}
        steps: Dict[str, List[Dict[str, JsonValue]]] = {task_of("T1.01"): [failure, dict(failure)]}
        _, run = self._group(tmp_path, files, list(files), steps)
        asyncio.run(run.execute())
        assert run.stopped == ["T1.01"]
        assert "T1.02" in run.started
        assert ("end", "T1.02") in run.timeline
        assert run.exit_code == ExitCode.FAILURE

    def test_a_group_whose_tickets_all_end_with_success_exits_with_success(self, tmp_path: Path) -> None:
        files = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]}
        _, run = self._group(tmp_path, files, list(files))
        asyncio.run(run.execute())
        assert run.stopped == []
        assert run.exit_code == ExitCode.SUCCESS

    def test_a_created_run_has_not_succeeded_yet(self, tmp_path: Path) -> None:
        _, run = self._group(tmp_path, {"T1.01": ["src/a.py"]}, ["T1.01"])
        assert run.exit_code == ExitCode.FAILURE
        assert run.started == []

    def test_one_ticket_runs_through_the_ticket_run_as_before(self, tmp_path: Path) -> None:
        root, run = self._group(tmp_path, {"T1.01": ["src/a.py"]}, ["T1.01"])
        asyncio.run(run.execute())
        assert run.exit_code == ExitCode.SUCCESS
        assert (root / "src" / "a.py").is_file()

    def test_one_merged_ticket_is_left_out_and_not_run(self, tmp_path: Path) -> None:
        root, tasks = a_project(tmp_path, {"T1.01": ["src/a.py"]})
        merge(root, "T1.01")
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        run = TicketGroupRun(root, ["T1.01"], adapter=adapter, limit=a_limit())
        asyncio.run(run.execute())
        assert run.left_out == ["T1.01"]
        assert run.started == []
        assert run.exit_code == ExitCode.SUCCESS
        assert adapter.runs() == []

    def test_one_finished_ticket_is_left_out_and_not_run(self, tmp_path: Path) -> None:
        root, tasks = a_project(tmp_path, {"T1.01": ["src/a.py"]})
        approve_push(TicketPlanFile(root / "docs" / "tickets" / "T1.01"))
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        run = TicketGroupRun(root, ["T1.01"], adapter=adapter, limit=a_limit())
        asyncio.run(run.execute())
        assert run.left_out == ["T1.01"]
        assert run.started == []
        assert run.exit_code == ExitCode.SUCCESS
        assert adapter.runs() == []

    def _awaiting(self, tmp_path: Path) -> Tuple[Path, TicketPlanFile, StandInWorkerAdapter, StandInHost]:
        root, tasks = a_project(tmp_path, {"T1.01": ["src/a.py"]})
        HarnessConfigFile().write(a_config(), root / "harness.yaml")
        git(root, "commit", "-q", "-a", "-m", "No language, so the done check of the finish needs no tool")
        origin = tmp_path / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", str(origin)], check=True, capture_output=True)
        git(root, "remote", "add", "origin", str(origin))
        git(root, "push", "-q", "origin", "develop")
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        host = StandInHost(a_config().git, root)
        first = TicketGroupRun(root, ["T1.01"], console=a_console(), adapter=adapter, limit=a_limit(), host=host)
        asyncio.run(first.execute())
        return root, TicketPlanFile(root / "docs" / "tickets" / "T1.01"), adapter, host

    def _again(self, root: Path, tmp_path: Path, host: StandInHost) -> TicketGroupRun:
        adapter = StandInWorkerAdapter(tmp_path / "second", root, [])
        return TicketGroupRun(root, ["T1.01"], console=a_console(), adapter=adapter, limit=a_limit(), host=host)

    def test_a_run_that_ends_awaiting_the_code_review_finishes_nothing(self, tmp_path: Path) -> None:
        root, plan, _, host = self._awaiting(tmp_path)
        assert plan.push() == "AWAITING CODE REVIEW"
        assert git(root, "branch", "--list", "feature/T1.01") == ""
        assert host.opened == []
        assert host.pushes == []

    def test_a_run_after_the_approval_makes_one_commit_and_opens_one_pull_request(self, tmp_path: Path) -> None:
        root, plan, _, host = self._awaiting(tmp_path)
        plan.write_push(plan.push_approved_line())
        run = self._again(root, tmp_path, host)
        asyncio.run(run.execute())
        assert git(root, "rev-list", "--count", "develop..feature/T1.01") == "1"
        assert len(host.opened) == 1
        assert "T1.01" in run.finished
        assert run.exit_code == ExitCode.SUCCESS

    def test_a_run_while_the_line_still_awaits_is_refused_and_commits_nothing(self, tmp_path: Path) -> None:
        root, _, _, host = self._awaiting(tmp_path)
        head = git(root, "rev-parse", "HEAD")
        run = self._again(root, tmp_path, host)
        with pytest.raises(SETicketPushAwaiting):
            asyncio.run(run.execute())
        assert git(root, "rev-parse", "HEAD") == head
        assert git(root, "branch", "--list", "feature/T1.01") == ""
        assert run.finished == []
        assert host.opened == []
