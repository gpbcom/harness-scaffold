from __future__ import annotations

# Standard library imports
import ast
import asyncio
import inspect
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.assignee.exception import SETicketAssigneeUnverified
from hscaffold.module.ticket.group.run.run import TicketGroupRun
from hscaffold.module.ticket.start.rule.assignee.assignee import StartAssignee
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.assignee.flow.stand_in_assignee import StandInAssignee
from tests.module.ticket.group.run.helpers import a_project, task_of
from tests.module.ticket.run.helpers import a_config, a_console, a_limit, git
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTicketGroupRunAssignee:
    def _files(self) -> Dict[str, List[str]]:
        return {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"], "T1.03": ["src/c.py"]}

    def _project(self, tmp_path: Path, files: Dict[str, List[str]]) -> Tuple[Path, StandInWorkerAdapter]:
        root, tasks = a_project(tmp_path, files)
        HarnessConfigFile().write(a_config(), root / "harness.yaml")
        git(root, "commit", "-q", "-a", "-m", "No language, so the done check of a run needs no tool")
        return root, StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)

    def _run(
        self,
        root: Path,
        refs: List[str],
        adapter: StandInWorkerAdapter,
        assignee: StandInAssignee,
        rule: Optional[StartRule] = None,
    ) -> TicketGroupRun:
        return TicketGroupRun(
            root, refs, console=a_console(), adapter=adapter, limit=a_limit(), rule=rule, assignee=assignee
        )

    def test_one_ticket_is_claimed_in_initialize_before_any_run_starts(self, tmp_path: Path) -> None:
        root, adapter = self._project(tmp_path, {"T1.01": ["src/a.py"]})
        assignee = StandInAssignee(root)
        run = self._run(root, ["T1.01"], adapter, assignee)
        assert run.assignee is assignee
        assert run.own == []
        asyncio.run(run.initialize())
        assert assignee.calls == [["T1.01"]]
        assert run.own == ["T1.01"]
        assert run.started == []
        assert adapter.requests == []

    def test_one_claimed_ticket_runs_and_is_claimed_once(self, tmp_path: Path) -> None:
        root, adapter = self._project(tmp_path, {"T1.01": ["src/a.py"]})
        assignee = StandInAssignee(root)
        run = self._run(root, ["T1.01"], adapter, assignee)
        asyncio.run(run.execute())
        assert assignee.calls == [["T1.01"]]
        assert run.started == ["T1.01"]
        assert run.exit_code == ExitCode.SUCCESS

    def test_one_ticket_of_someone_else_is_held_and_no_agent_is_called(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root, adapter = self._project(tmp_path, {"T1.01": ["src/a.py"]})
        assignee = StandInAssignee(root, own=[])
        run = self._run(root, ["T1.01"], adapter, assignee)
        asyncio.run(run.execute())
        reason = StartAssignee.REASON.format(ticket="T1.01")
        printed = " ".join(capsys.readouterr().out.split())
        assert assignee.calls == [["T1.01"]]
        assert run.held == {"T1.01": [reason]}
        assert TicketGroupRun.HELD_LINE.format(ticket="T1.01", reasons=reason) in printed
        assert run.started == []
        assert run.timeline == []
        assert adapter.requests == []
        assert adapter.runs() == []
        assert run.exit_code == ExitCode.SUCCESS

    def test_a_group_is_claimed_once_in_group_order_before_any_run_starts(self, tmp_path: Path) -> None:
        root, adapter = self._project(tmp_path, self._files())
        assignee = StandInAssignee(root, own=["T1.01", "T1.02"])
        run = self._run(root, ["T1.03", "T1.01", "T1.02"], adapter, assignee)
        asyncio.run(run.initialize())
        assert assignee.calls == [["T1.01", "T1.02", "T1.03"]]
        assert run.own == ["T1.01", "T1.02"]
        assert run.started == []
        assert adapter.requests == []

    def test_a_ticket_of_the_group_held_by_someone_else_never_starts_and_the_others_do(self, tmp_path: Path) -> None:
        root, adapter = self._project(tmp_path, self._files())
        assignee = StandInAssignee(root, own=["T1.01", "T1.02"])
        run = self._run(root, ["T1.01", "T1.02", "T1.03"], adapter, assignee)
        asyncio.run(run.execute())
        assert assignee.calls == [["T1.01", "T1.02", "T1.03"]]
        assert sorted(run.started) == ["T1.01", "T1.02"]
        assert run.held == {"T1.03": [StartAssignee.REASON.format(ticket="T1.03")]}
        assert task_of("T1.03") not in {line["task"] for line in adapter.runs()}
        assert run.stopped == []
        assert run.exit_code == ExitCode.SUCCESS

    @pytest.mark.parametrize("refs", [["T1.01"], ["T1.01", "T1.02", "T1.03"]])
    def test_an_account_that_cannot_be_verified_comes_out_and_nothing_starts(
        self, tmp_path: Path, refs: List[str]
    ) -> None:
        root, adapter = self._project(tmp_path, self._files())
        error = SETicketAssigneeUnverified("The account is not verified.", "State who you are.")
        run = self._run(root, refs, adapter, StandInAssignee(root, error=error))
        with pytest.raises(SETicketAssigneeUnverified):
            asyncio.run(run.execute())
        assert run.started == []
        assert run.timeline == []
        assert run.single is None
        assert adapter.requests == []
        assert adapter.runs() == []

    @pytest.mark.parametrize("refs", [["T1.01"], ["T1.01", "T1.02", "T1.03"]])
    def test_a_rule_given_to_the_run_is_kept(self, tmp_path: Path, refs: List[str]) -> None:
        root, adapter = self._project(tmp_path, self._files())
        rule = StartRule(root, a_config(["python"]), a_limit())
        run = self._run(root, refs, adapter, StandInAssignee(root), rule)
        asyncio.run(run.initialize())
        assert run.rule is rule

    def test_no_assignee_or_forced_start_call_is_sent_to_a_thread(self) -> None:
        module = inspect.getmodule(TicketGroupRun)

        assert module is not None
        tree = ast.parse(inspect.getsource(module))
        threaded = [
            ast.unparse(node)
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and ast.unparse(node.func).endswith("to_thread")
        ]
        claiming = ("assignee", "_claim", "ensure", "require", "force")
        assert [call for call in threaded if any(name in call for name in claiming)] == []
        assert inspect.iscoroutinefunction(TicketGroupRun._claim)
