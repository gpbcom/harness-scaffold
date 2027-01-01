from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, Dict, List, Type

import pytest

from hscaffold.engine.orchestrator.run.graph.exception import (
    SEGraphAgentUnknown,
    SEGraphCycle,
    SEGraphError,
    SEGraphFileShared,
)
from hscaffold.engine.orchestrator.run.graph.graph import TaskGraph
from hscaffold.engine.orchestrator.worktree.exception import SEWorktreeActionRefusedError
from hscaffold.engine.orchestrator.worktree.guard.guard import GitGuard
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.engine.orchestrator.run.graph.enums import AgentRole
from hscaffold.model.engine.orchestrator.run.graph.task.exception import SEInvalidPlanTaskException
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.guard.ownership.ownership import GuardOwnershipHook
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.run.helpers import TICKET, a_task, git

AGENT_ROLES: Dict[str, AgentRole] = {"doc-writer": AgentRole.OTHER}
OWNERSHIP: Dict[str, List[str]] = {"K01": ["src/k01.py"], "K02": ["src/k02.py"]}


def write(worktree: Worktree, name: str, text: str = "x = 1\n") -> None:
    (worktree.path / name).write_text(text, encoding="utf-8")


def a_write_of(worktree: Worktree, name: str) -> HookDecision:
    event = HookEvent(name=HookName.GUARD_OWNERSHIP, tool="claude-code", cwd=str(worktree.path), paths=[name])
    return asyncio.run(GuardOwnershipHook().decide(event, RuleHooksConfig()))


class TestWorkerParity:
    def test_each_worker_has_its_own_worktree_from_one_commit(
        self, repository: Path, start_worker: Callable[[str], Worktree]
    ) -> None:
        """Proves the parity rows of ``TKT-32`` and ``.claude/scripts/team/worker_worktrees.py``."""
        head = git(repository, "rev-parse", "HEAD")

        first, second = start_worker("K01"), start_worker("K02")

        assert first.path != second.path
        assert first.start_commit == second.start_commit == head
        assert git(repository, "rev-parse", "HEAD") == head

    @pytest.mark.xfail(strict=True, reason="The engine lacks a branch of each worker of its own.")
    def test_each_worker_works_on_its_own_team_branch(self, start_worker: Callable[[str], Worktree]) -> None:
        """Proves the parity rows of ``TKT-32`` and ``.claude/scripts/team/worker_worktrees.py``."""
        worktree = start_worker("K01")

        assert git(worktree.path, "branch", "--show-current").startswith(f"team/{TICKET}/")

    @pytest.mark.xfail(strict=True, reason="The engine lacks a second start that keeps a worker's work.")
    def test_a_second_start_changes_nothing(self, start_worker: Callable[[str], Worktree]) -> None:
        """Proves the parity row of ``.claude/scripts/team/worker_worktrees.py``."""
        write(start_worker("K01"), "src/k01.py")

        again = start_worker("K01")

        assert (again.path / "src" / "k01.py").is_file()

    def test_a_write_outside_the_files_of_a_worker_is_refused(self, start_worker: Callable[[str], Worktree]) -> None:
        """Proves the parity row of ``TKT-32``."""
        worktree = start_worker("K01")

        assert a_write_of(worktree, "src/k01.py").verdict == HookVerdict.ALLOW
        assert a_write_of(worktree, "src/k02.py").verdict == HookVerdict.REFUSE

    @pytest.mark.xfail(strict=True, reason="The engine lacks a record of the blocker a refused write raises.")
    def test_a_refused_write_is_recorded_as_a_blocker(
        self, tmp_path: Path, start_worker: Callable[[str], Worktree]
    ) -> None:
        """Proves the parity row of ``TKT-32``."""
        worktree = start_worker("K01")
        before = set(tmp_path.rglob("*"))

        a_write_of(worktree, "src/k02.py")

        written = [path for path in set(tmp_path.rglob("*")) - before if path.is_file()]
        assert any(b"src/k02.py" in path.read_bytes() for path in written)

    @pytest.mark.parametrize("command", ["git push origin team/T1.01/backend-engineer", "git merge develop"])
    def test_a_worker_neither_pushes_nor_merges(self, command: str) -> None:
        """Proves the parity row of ``TKT-32``."""
        with pytest.raises(SEWorktreeActionRefusedError):
            GitGuard("K01").check(command)

    @pytest.mark.xfail(strict=True, reason="The engine lacks a record of each check a worker runs.")
    def test_a_hand_off_holds_the_checks_and_commits_of_the_worker(
        self, repository: Path, start_worker: Callable[[str], Worktree]
    ) -> None:
        """Proves the parity rows of ``.claude/scripts/team/worker_checks.py`` and ``TKT-32``."""
        worktree = start_worker("K01")
        write(worktree, "src/k01.py")

        handoff = asyncio.run(HandoffFile(repository, TICKET).save(worktree, HandoffStatus.DONE))

        record = handoff.model_dump(mode="json", by_alias=True)
        assert {"checks", "commits"} <= set(record)

    def test_a_hand_off_with_a_file_of_another_task_integrates_nothing(
        self, repository: Path, start_worker: Callable[[str], Worktree]
    ) -> None:
        """Proves the parity row of ``.claude/scripts/team/worker_handoff.py``."""
        worktree = start_worker("K01")
        write(worktree, "src/k01.py")
        write(worktree, "src/k02.py")
        handoffs = HandoffFile(repository, TICKET)
        asyncio.run(handoffs.save(worktree, HandoffStatus.DONE))

        result = asyncio.run(handoffs.integrate(["K01"], OWNERSHIP))

        assert result.model_dump()["refused"] == {"K01": ["src/k02.py"]}
        assert not (repository / "src" / "k01.py").exists()

    @pytest.mark.xfail(strict=True, reason="The engine lacks the holding back of a blocked hand-off.")
    def test_nothing_of_a_blocked_hand_off_is_integrated(
        self, repository: Path, start_worker: Callable[[str], Worktree]
    ) -> None:
        """Proves the parity rows of ``.claude/scripts/team/worker_handoff.py`` and ``TKT-32``."""
        worktree = start_worker("K01")
        write(worktree, "src/k01.py")
        handoffs = HandoffFile(repository, TICKET)
        asyncio.run(handoffs.save(worktree, HandoffStatus.BLOCKED, blocked_by=["src/k02.py"]))

        asyncio.run(handoffs.integrate(["K01"], OWNERSHIP))

        assert not (repository / "src" / "k01.py").exists()

    @pytest.mark.xfail(strict=True, reason="The engine lacks a hand-off of the commits of a worker's own branch.")
    def test_a_worker_commits_and_then_hands_off(
        self, repository: Path, start_worker: Callable[[str], Worktree]
    ) -> None:
        """Proves the parity rows of ``.claude/scripts/team/worker_handoff.py`` and ``TKT-32``."""
        worktree = start_worker("K01")
        write(worktree, "src/k01.py")
        git(worktree.path, "add", "src/k01.py")
        git(worktree.path, "commit", "-q", "-m", "Add the file of the task")

        handoff = asyncio.run(HandoffFile(repository, TICKET).save(worktree, HandoffStatus.DONE))

        assert handoff.files == ["src/k01.py"]

    @pytest.mark.parametrize(
        ("tasks", "refusal"),
        [
            ([a_task("K01", depends_on=["K02"]), a_task("K02", depends_on=["K01"])], SEGraphCycle),
            ([a_task("K01", files=["src/a.py"]), a_task("K02", files=["src/a.py"])], SEGraphFileShared),
            ([a_task("K01", agent="stranger")], SEGraphAgentUnknown),
        ],
    )
    def test_a_contract_with_a_cycle_an_overlap_or_an_unknown_role_is_refused(
        self, tasks: List[PlanTask], refusal: Type[SEGraphError]
    ) -> None:
        """Proves the parity row of ``.claude/scripts/contracts/work_contract.py``."""
        with pytest.raises(refusal):
            TaskGraph(tasks, AGENT_ROLES).validate()

    def test_a_task_with_no_check_is_refused(self) -> None:
        """Proves the parity row of ``.claude/scripts/contracts/work_contract.py``."""
        data = a_task("K01").model_dump(mode="json", by_alias=True)

        with pytest.raises(SEInvalidPlanTaskException):
            PlanTask.model_validate({**data, "done-when": ""})

    def test_a_requirement_that_no_task_covers_is_named(self) -> None:
        """Proves the parity row of ``.claude/scripts/contracts/work_contract.py``."""
        assert TaskGraph([a_task("K01")], AGENT_ROLES).uncovered(["REQ-T01-01"]) == ["REQ-T01-01"]

    def test_a_change_to_an_approved_contract_is_told_apart(self, repository: Path) -> None:
        """Proves the parity row of ``.claude/scripts/contracts/work_contract.py``."""
        plan = TicketPlanFile(repository / "docs" / "tickets" / TICKET)
        approved = plan.digest()
        assert plan.approved()

        plan.write("Sample", [a_task("K01", files=["src/other.py"])])

        assert plan.digest() != approved
        assert not plan.approved()

    @pytest.mark.xfail(strict=True, reason="The engine lacks a starting commit in an approved plan.")
    def test_an_approved_contract_records_its_starting_commit(self, repository: Path) -> None:
        """Proves the parity rows of ``.claude/scripts/contracts/work_contract.py`` and ``TKT-32``."""
        start = git(repository, "rev-parse", "HEAD")
        git(repository, "commit", "-q", "--allow-empty", "-m", "A later commit")

        worktree = asyncio.run(WorktreeFolder(repository, TICKET).create("K01"))

        assert worktree.start_commit == start
