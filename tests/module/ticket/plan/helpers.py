from __future__ import annotations

# Standard library imports
from typing import List, Optional

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


def a_task(
    task_id: str,
    agent: str = "doc-writer",
    depends_on: Optional[List[str]] = None,
    files: Optional[List[str]] = None,
    brief: Optional[str] = None,
    title: Optional[str] = None,
) -> PlanTask:
    """Build a valid plan task, owning one file named after its id unless told otherwise."""
    return PlanTask(
        id=task_id,
        title=title if title is not None else f"Task {task_id}",
        agent=agent,
        depends_on=depends_on if depends_on is not None else [],
        files=files if files is not None else [f"src/{task_id.lower()}.py"],
        brief=brief if brief is not None else f"Do the work of {task_id}.",
        done_when=f"The work of {task_id} is done.",
    )


def a_plan() -> List[PlanTask]:
    """Build a valid plan of three waves: two test writers, two implementers and one doc writer."""
    return [
        a_task("K01", agent="test-writer"),
        a_task("K02", agent="test-writer"),
        a_task("K03", agent="implementer", depends_on=["K01"]),
        a_task("K04", agent="implementer", depends_on=["K02"]),
        a_task("K05", agent="doc-writer", depends_on=["K03", "K04"]),
    ]
