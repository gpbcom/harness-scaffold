from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from pydantic import JsonValue

from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.shaping.shaping import StepShaping
from hscaffold.module.lifecycle.override.figure.figure import OverrideFigures
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader

HASH = "sha256:" + "a" * 64
OTHER_HASH = "sha256:" + "b" * 64
OWN_FILE = "src/sample/secret-plan.py"
VARIANT_PATH = "agents/reviewer.md"
START = datetime(2026, 3, 10, 9, 0, 0, tzinfo=UTC)

Step = Tuple[datetime, Optional[float], Optional[StepShaping]]


def at(day: int, seconds: float = 0) -> datetime:
    """Give a time a number of days and seconds after the start."""
    return START + timedelta(days=day, seconds=seconds)


def a_shaping(digest: str = HASH, kind: str = "override") -> StepShaping:
    """Build the shaping of a step with one input holding the hash."""
    given = {"kind": kind, "hash": digest, "path": VARIANT_PATH}
    if kind == "workflow-pack":
        given = {"kind": kind, "hash": digest, "name": "standard"}
    return StepShaping.model_validate({"inputs": [given]})


def a_step(day: int, seconds: Optional[float] = 60, shaping: Optional[StepShaping] = None) -> Step:
    """Build one step, left running when it has no duration."""
    return at(day), seconds, shaping


def a_clock(moment: datetime) -> Callable[[], datetime]:
    """Give a clock stopped at a moment."""
    return lambda: moment


def a_journal(root: Path, ticket: str, steps: List[Step]) -> None:
    """Write the step records of a ticket, one task per step, with a fixed clock."""
    git_dir = root / ".git"
    tasks: List[Dict[str, JsonValue]] = [{"id": f"K{number:02d}"} for number in range(1, len(steps) + 1)]
    JournalRecorder(git_dir, ticket, clock=a_clock(START)).begin([OWN_FILE], tasks)
    for number, (started, seconds, shaping) in enumerate(steps, start=1):
        task_id = f"K{number:02d}"
        JournalRecorder(git_dir, ticket, clock=a_clock(started)).task_started(task_id)
        if seconds is None:
            continue
        ended = started + timedelta(seconds=seconds)
        JournalRecorder(git_dir, ticket, clock=a_clock(ended)).task_ended(
            task_id, JournalTaskState.HANDED_OFF, handoff=f"patches/{task_id}.patch", shaping=shaping
        )


def the_figures(root: Path) -> OverrideFigures:
    """Give the figures of a project, with its own facts reader."""
    (root / ".git").mkdir(parents=True, exist_ok=True)
    return OverrideFigures(root, facts=PhaseFactsReader(root))
