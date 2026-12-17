from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.enums import AgentRole
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask

AGENT_ROLES: Dict[str, AgentRole] = {
    "test-writer": AgentRole.TESTS,
    "implementer": AgentRole.CODE,
    "doc-writer": AgentRole.OTHER,
}


def a_task(
    task_id: str,
    agent: str = "doc-writer",
    depends_on: Optional[List[str]] = None,
    files: Optional[List[str]] = None,
) -> PlanTask:
    """Build a valid plan task, owning one file named after its id unless told otherwise."""
    return PlanTask(
        id=task_id,
        title=f"Task {task_id}",
        agent=agent,
        depends_on=depends_on if depends_on is not None else [],
        files=files if files is not None else [f"src/{task_id.lower()}.py"],
        brief=f"Do the work of {task_id}.",
        done_when=f"The work of {task_id} is done.",
    )
