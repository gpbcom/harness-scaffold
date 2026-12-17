from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.plan.document.document import TicketPlanFile

TICKET = "T1.01"
TOTAL_BYTES = 1000


def a_task(
    task_id: str,
    agent: str = "doc-writer",
    depends_on: Optional[List[str]] = None,
    files: Optional[List[str]] = None,
    brief: str = "",
    interface: str = "",
) -> PlanTask:
    """Build one task, its files defaulting to ``src/<id in lower case>.py``."""
    return PlanTask(
        id=task_id,
        title=f"Task {task_id}",
        agent=agent,
        depends_on=list(depends_on) if depends_on is not None else [],
        files=list(files) if files is not None else [f"src/{task_id.lower()}.py"],
        brief=brief if brief else f"Do the work of {task_id}.",
        done_when=f"The work of {task_id} is done.",
        interface=interface,
    )


def a_config(languages: Optional[List[str]] = None) -> HarnessConfig:
    """Build a harness configuration with the tickets module on and the Claude Code tool."""
    return HarnessConfig.model_validate(
        {
            "project": {"name": "demo"},
            "languages": list(languages) if languages is not None else [],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"tickets": True},
        }
    )


def a_limit(max_agents: int = 8) -> LimitGate:
    """Build a gate whose meter reads 10 percent of CPU and of memory, whatever the real machine does."""
    meter = MachineMeter(cpu_reader=lambda: 10.0, memory_reader=lambda: (TOTAL_BYTES // 10, TOTAL_BYTES))
    return LimitGate(meter, OrchestratorConfig.model_validate({"max-agents": max_agents}))


def write_approved_plan(root: Path, tasks: List[PlanTask], approved: bool = True) -> TicketPlanFile:
    """Write harness.yaml and the plan of the ticket under ``root``, approved unless told otherwise."""
    HarnessConfigFile().write(a_config(), root / "harness.yaml")
    plan = TicketPlanFile(root / "docs" / "tickets" / TICKET)
    plan.write("Sample", tasks)
    if approved:
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(TicketPlanFile.AWAITING, TicketPlanFile.APPROVED, 1), encoding="utf-8")
    return plan


def git(root: Path, *arguments: str) -> str:
    """Run git in ``root`` and return its output, stripped."""
    result = subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True, text=True, encoding="utf-8")
    return result.stdout.strip()


def worktrees(root: Path) -> List[str]:
    """List the ``worktree`` lines of ``git worktree list --porcelain``."""
    return [line for line in git(root, "worktree", "list", "--porcelain").splitlines() if line.startswith("worktree ")]
