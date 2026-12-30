from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List

import pytest
import typer
from typer.core import TyperGroup

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.ticket.start.enums import StartPlace, StartState
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict
from hscaffold.module.ticket.group.group import TicketGroup
from hscaffold.module.ticket.group.planning.planning import TicketGroupPlanning
from hscaffold.module.ticket.group.run.run import TicketGroupRun
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.e2e.parity.start.conftest import (
    CommandRunner,
    ProjectFactory,
    RoadmapFactory,
    RowReader,
    RuleFactory,
)
from tests.module.ticket.group.planning.helpers import a_console as a_plain_console
from tests.module.ticket.group.planning.helpers import write_plan
from tests.module.ticket.group.run.helpers import merge, overlapped
from tests.module.ticket.plan.planning.helpers import adapter, an_answer, prompts, valid_tasks
from tests.module.ticket.run.helpers import a_config, a_console, a_limit, git
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter
from tests.module.ticket.start.rule.rule.helpers import begin_journal
from tests.module.ticket.start.rule.rule.helpers import write_plan as write_rule_plan


class TestStartRuleParity:
    def _judge(self, rule: StartRule, root: Path, row: RowReader, ticket: str, running: List[str]) -> StartVerdict:
        group = [ticket, *running]
        return asyncio.run(rule.judge(row(root, ticket), group, set(running)))

    def test_a_ticket_waits_for_its_prerequisite_until_it_is_merged(
        self, planned_project: ProjectFactory, ticket_row: RowReader, start_rule: RuleFactory
    ) -> None:
        """Proves the parity row of ``TKT-16``."""
        root, _ = planned_project({"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]}, {"T1.02": ["T1.01"]})
        held = self._judge(start_rule(root), root, ticket_row, "T1.02", [])
        assert held.state is StartState.HELD
        assert held.reasons == [StartRule.PREREQUISITE_REASON.format(ticket="T1.01")]
        merge(root, "T1.01")
        assert self._judge(start_rule(root), root, ticket_row, "T1.02", []).state is StartState.READY

    def test_a_ticket_waits_for_a_running_ticket_that_changes_one_of_its_files(
        self, planned_project: ProjectFactory, ticket_row: RowReader, start_rule: RuleFactory
    ) -> None:
        """Proves the parity row of ``TKT-16``."""
        root, _ = planned_project({"T1.01": ["src/a.py"], "T1.02": ["src/a.py"], "T1.03": ["src/c.py"]})
        begin_journal(root, "T1.01")
        held = self._judge(start_rule(root), root, ticket_row, "T1.02", ["T1.01"])
        assert held.reasons == [StartRule.FILE_REASON.format(file="src/a.py", ticket="T1.01")]
        free = self._judge(start_rule(root), root, ticket_row, "T1.03", ["T1.01"])
        assert free.state is StartState.READY
        assert free.place is StartPlace.CHECKOUT

    def test_a_ticket_sharing_only_a_mergeable_file_starts_in_its_own_worktree(
        self, planned_project: ProjectFactory, ticket_row: RowReader, start_rule: RuleFactory
    ) -> None:
        """Proves the parity row of ``TKT-16``."""
        root, _ = planned_project({"T1.01": ["README.md"], "T1.02": ["README.md"]})
        begin_journal(root, "T1.01")
        verdict = self._judge(start_rule(root), root, ticket_row, "T1.02", ["T1.01"])
        assert verdict.state is StartState.READY
        assert verdict.place is StartPlace.WORKTREE

    def test_tickets_with_their_own_files_run_at_once(self, tmp_path: Path, planned_project: ProjectFactory) -> None:
        """Proves the parity row of ``TKT-16``."""
        root, tasks = planned_project({"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]})
        HarnessConfigFile().write(a_config(), root / "harness.yaml")
        git(root, "commit", "-q", "-a", "-m", "No language")
        worker = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        run = TicketGroupRun(root, ["T1.01", "T1.02"], console=a_console(), adapter=worker, limit=a_limit())
        asyncio.run(run.execute())
        assert run.exit_code == ExitCode.SUCCESS
        assert sorted(run.started) == ["T1.01", "T1.02"]
        assert overlapped(run.timeline, "T1.01", "T1.02")

    @pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="The engine lacks an area lock between the tickets of one checkout."
    )
    def test_two_tickets_of_one_area_do_not_run_in_the_same_checkout(
        self, planned_project: ProjectFactory, ticket_row: RowReader, start_rule: RuleFactory
    ) -> None:
        """Proves the parity row of ``TKT-16``."""
        root, _ = planned_project({"T1.01": ["backend/x/a.py"], "T1.02": ["backend/x/b.py"]})
        begin_journal(root, "T1.01")
        row = ticket_row(root, "T1.02").model_copy(update={"where": "`backend/x/`"})
        verdict = asyncio.run(start_rule(root).judge(row, ["T1.01", "T1.02"], {"T1.01"}))
        assert verdict.state is StartState.HELD

    @pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="The engine lacks the choice of the largest set of tickets to start."
    )
    def test_the_largest_set_of_tickets_that_share_no_file_starts(
        self, tmp_path: Path, planned_project: ProjectFactory
    ) -> None:
        """Proves the parity row of ``TKT-16``."""
        files = {"T1.01": ["src/a.py", "src/b.py"], "T1.02": ["src/a.py"], "T1.03": ["src/b.py"]}
        root, tasks = planned_project(files)
        worker = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        run = TicketGroupRun(root, list(files), console=a_console(), adapter=worker, limit=a_limit())
        asyncio.run(run.execute())
        assert sorted(run.started) == ["T1.02", "T1.03"]

    @pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="The engine lacks the check of a checkout behind its prerequisites."
    )
    def test_a_checkout_without_a_merged_prerequisite_does_not_start_the_ticket(
        self, planned_project: ProjectFactory, ticket_row: RowReader, start_rule: RuleFactory
    ) -> None:
        """Proves the parity row of ``TKT-16``."""
        root, _ = planned_project({"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]}, {"T1.02": ["T1.01"]})
        merge(root, "T1.01")
        git(root, "update-ref", "refs/remotes/origin/develop", "HEAD")
        git(root, "reset", "-q", "--soft", "HEAD~1")
        assert self._judge(start_rule(root), root, ticket_row, "T1.02", []).state is StartState.HELD

    @pytest.mark.parametrize("finished", [False, True], ids=["merged", "finished-and-approved"])
    def test_a_done_ticket_is_done_whatever_it_left_behind(
        self,
        planned_project: ProjectFactory,
        ticket_row: RowReader,
        start_rule: RuleFactory,
        finished: bool,
    ) -> None:
        """Proves the parity row of ``TKT-23``."""
        root, _ = planned_project({"T1.01": ["src/a.py"], "T1.02": ["src/a.py"]})
        begin_journal(root, "T1.01")
        if finished:
            write_rule_plan(root, "T1.01", ["src/a.py"], finished=True)
        else:
            merge(root, "T1.01")
        assert self._judge(start_rule(root), root, ticket_row, "T1.01", []).state is StartState.DONE
        group = TicketGroup(root)
        assert [row.id for row in asyncio.run(group.resolve(["P1"]))] == ["T1.02"]
        assert group.left_out == ["T1.01"]

    def test_a_done_ticket_holds_no_file_once_its_push_is_approved(
        self, planned_project: ProjectFactory, ticket_row: RowReader, start_rule: RuleFactory
    ) -> None:
        """Proves the parity row of ``TKT-23``."""
        root, _ = planned_project({"T1.01": ["src/a.py"], "T1.02": ["src/a.py"]})
        write_rule_plan(root, "T1.01", ["src/a.py"], finished=True)
        assert self._judge(start_rule(root), root, ticket_row, "T1.02", []).state is StartState.READY

    def test_running_a_group_again_starts_nothing_twice(self, tmp_path: Path, planned_project: ProjectFactory) -> None:
        """Proves the parity row of ``TKT-23``."""
        root, tasks = planned_project({"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]})
        worker = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        refs = ["T1.01", "T1.02"]
        asyncio.run(TicketGroupRun(root, refs, console=a_console(), adapter=worker, limit=a_limit()).execute())
        first = len(worker.runs())
        again = TicketGroupRun(root, refs, console=a_console(), adapter=worker, limit=a_limit())
        asyncio.run(again.execute())
        assert again.started == []
        assert sorted(again.left_out) == refs
        assert len(worker.runs()) == first

    def test_planning_a_group_again_keeps_the_plans(self, roadmap_project: RoadmapFactory) -> None:
        """Proves the parity row of ``TKT-23``."""
        root = roadmap_project({"T1.01": [], "T1.02": []})
        write_plan(root, "T1.01")
        write_plan(root, "T1.02")
        console, _ = a_plain_console()
        worker = adapter(root, "log", [an_answer(valid_tasks())])
        flow = TicketGroupPlanning(root, console=console, adapter=worker)
        assert asyncio.run(flow.plan(["P1"])) == ExitCode.SUCCESS
        assert flow.kept == ["T1.01", "T1.02"]
        assert flow.planned == []
        assert prompts(root, "log", "planner") == []

    def test_a_held_ticket_says_what_holds_it_and_starts_no_agent(
        self, tmp_path: Path, planned_project: ProjectFactory, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Proves the parity row of ``tickets-check``."""
        root, tasks = planned_project({"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]}, {"T1.02": ["T1.01"]})
        worker = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        run = TicketGroupRun(root, ["T1.02"], console=a_console(), adapter=worker, limit=a_limit())
        asyncio.run(run.execute())
        reason = StartRule.PREREQUISITE_REASON.format(ticket="T1.01")
        assert run.held == {"T1.02": [reason]}
        assert reason in " ".join(capsys.readouterr().out.split())
        assert run.started == []
        assert worker.runs() == []

    def test_a_forced_start_leaves_no_refusal_without_an_assignee_condition(
        self, planned_project: ProjectFactory, ticket_row: RowReader, start_rule: RuleFactory
    ) -> None:
        """Proves the parity rows of ``TKT-16`` and ``tickets-check``."""
        root, _ = planned_project({"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]}, {"T1.02": ["T1.01"]})
        rule = start_rule(root)
        row = ticket_row(root, "T1.02")
        verdict = asyncio.run(rule.judge(row, ["T1.02"], set()))
        assert verdict.state is StartState.HELD
        assert rule.force(row, verdict) == []

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="The engine lacks --force on ticket run.")
    def test_the_person_can_force_a_run_from_the_command_line(self) -> None:
        """Proves the parity rows of ``TKT-16`` and ``tickets-check``."""
        application = typer.main.get_command(HscaffoldCommand().application())
        assert isinstance(application, TyperGroup)
        ticket = application.commands["ticket"]
        assert isinstance(ticket, TyperGroup)
        options = [option for param in ticket.commands["run"].params for option in param.opts]
        assert "--force" in options

    @pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="The engine lacks a command that only checks a start."
    )
    def test_a_start_can_be_checked_without_starting(
        self, planned_project: ProjectFactory, command_line: CommandRunner
    ) -> None:
        """Proves the parity row of ``tickets-check``."""
        root, _ = planned_project({"T1.01": ["src/a.py"]})
        code, _ = command_line(root, "ticket", "check", "T1.01")
        assert code == ExitCode.SUCCESS
