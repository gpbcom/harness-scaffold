from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.plan.catalog.catalog import PlanQuestionCatalog
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.question.detection.detection import PlanQuestionDetection
from hscaffold.module.ticket.plan.question.review.review import PlanQuestionReview
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.ticket.plan.helpers import a_task
from tests.module.ticket.plan.question.conftest import terminal

REQUIREMENT = "BR-F5-14"
DATA_MODEL_PAGE = "docs/technical/data/data-model.md"
TITLE = "A sample ticket"


def a_catalog() -> PlanQuestionCatalog:
    """Build a catalogue that does not depend on app.yaml."""
    return PlanQuestionCatalog(
        compose=["*/compose.yaml"],
        data_model=["*/data-model.md"],
        image=["*/dockerfile", "*/charts/*"],
        requirements=["BR", "NFR", "REQ", "UC"],
        storage=["*/models/*", "*/migrations/*"],
    )


def covering_tasks() -> List[PlanTask]:
    """Build two tasks, a test writer then an implementer, that cover nothing and change no storage."""
    return [a_task("K01", agent="test-writer"), a_task("K02", agent="implementer", depends_on=["K01"])]


def storage_tasks(count: int = 1) -> List[PlanTask]:
    """Build a test writer and ``count`` implementers, each owning a file of the storage patterns."""
    tasks = [a_task("K01", agent="test-writer")]
    for number in range(2, count + 2):
        tasks.append(
            a_task(
                f"K0{number}",
                agent="implementer",
                depends_on=["K01"],
                files=[f"src/shop/models/part{number}.py"],
            )
        )
    return tasks


def a_project(
    root: Path,
    tasks: Optional[List[PlanTask]] = None,
    requirements: Optional[List[str]] = None,
) -> Path:
    """Write a sample project in ``root`` and give the folder of its ticket.

    The ticket page cites ``requirements`` (the one requirement when ``None``), the plan is written by
    ``TicketPlanFile.write``, PROGRESS.md exists, and a data model page is under docs.
    """
    cited = [REQUIREMENT] if requirements is None else requirements
    folder = root / "docs" / "tickets" / "T9.01"
    folder.mkdir(parents=True)
    lines = ["# T9.01: A sample ticket", "", "## Requirements", ""]
    lines.extend(f"- {item}: a rule of the sample." for item in cited)
    (folder / PlanQuestionReview.TICKET_FILE).write_text("\n".join(lines) + "\n", encoding="utf-8")
    page = root / DATA_MODEL_PAGE
    page.parent.mkdir(parents=True)
    page.write_text("# Data model\n", encoding="utf-8")
    TicketPlanFile(folder).write(TITLE, tasks if tasks is not None else covering_tasks())
    TicketProgressFile(folder).create()
    return folder


def approve(folder: Path) -> None:
    """Write the approval line on the first line of the plan, as the person does."""
    path = folder / TicketPlanFile.FILE_NAME
    text = path.read_text(encoding="utf-8")
    first, rest = text.split("\n", 1)
    assert first == TicketPlanFile(folder).awaiting_line()
    path.write_text(TicketPlanFile(folder).approved_line() + "\n" + rest, encoding="utf-8")


def run_review(
    root: Path, folder: Path, lines: List[str], interactive: bool = True
) -> Tuple[bool, str, TerminalConsole]:
    """Run one review with a terminal that types ``lines``, and give its result, its output and its console."""
    console, stream = terminal(lines, interactive)
    detection = PlanQuestionDetection(root, catalog=a_catalog())
    review = PlanQuestionReview(root, folder, console, detection)
    result = review.review(TITLE)
    return result, stream.getvalue(), console


def unread(console: TerminalConsole) -> str:
    """Give what the terminal's input still holds, which is all of it when nothing was read."""
    return console.probe.in_stream().read()
