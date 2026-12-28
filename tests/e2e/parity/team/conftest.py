from __future__ import annotations

import asyncio
import shutil
from pathlib import Path
from typing import Callable, Dict, List, Optional

import pytest
import yaml

from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookMode, HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.guard.role.role import GuardRoleHook
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_task, write_approved_plan

READING = ["Read", "Grep", "Glob"]
CI_ROLES: Dict[str, List[str]] = {
    "architect": READING,
    "backend-engineer": [*READING, "Edit", "Write", "Bash"],
    "code-reviewer": [*READING, "Bash(git diff)", "Bash(git log)", "Bash(git show)"],
    "release-engineer": [*READING, "Edit", "Bash"],
}


@pytest.fixture
def ci_project(tmp_path: Path) -> Path:
    """A project whose ``harness.yaml`` gives each CI role its tools."""
    root = tmp_path / "ci"
    root.mkdir()
    text = yaml.safe_dump({"orchestrator": {"ci-roles": CI_ROLES}})
    (root / "harness.yaml").write_text(text, encoding="utf-8")
    return root


@pytest.fixture
def role_call(ci_project: Path) -> Callable[..., HookDecision]:
    """Ask the role guard about one tool call of a role in the CI."""

    def call(
        role: Optional[str],
        tool: str,
        command: Optional[str] = None,
        mode: HookMode = HookMode.CI,
        agent: Optional[str] = None,
    ) -> HookDecision:
        environment = {GuardRoleHook.ROLE_SETTING: role} if role else {}
        event = HookEvent(
            name=HookName.GUARD_ROLE,
            tool="claude-code",
            cwd=str(ci_project),
            mode=mode,
            tool_name=tool,
            command=command,
            agent_id=agent,
        )
        return asyncio.run(GuardRoleHook(environment).decide(event, RuleHooksConfig()))

    return call


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    """A Git project with one commit and an approved plan of two tasks of one wave."""
    if shutil.which("git") is None:
        pytest.skip("git is missing")
    root = SampleRepository().create(tmp_path)
    write_approved_plan(root, [a_task("K01"), a_task("K02")])
    return root


@pytest.fixture
def start_worker(repository: Path) -> Callable[[str], Worktree]:
    """Give a task of the plan its worktree."""

    def start(task: str) -> Worktree:
        return asyncio.run(WorktreeFolder(repository, TICKET).create(task))

    return start
