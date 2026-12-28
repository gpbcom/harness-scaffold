from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
import sys
from pathlib import Path
from typing import Callable, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.module.rule.efficiency.phase.phase import PhaseFacts
from hscaffold.model.module.rule.efficiency.ticket.ticket import TicketFacts
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.rule.efficiency.writing.writing import EfficiencyReportWriting
from hscaffold.module.ticket.phase.end.end import PhaseEnd
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from tests.core.git.sample_repository import SampleRepository
from tests.module.spec.check.helpers import CheckProject
from tests.module.ticket.run.helpers import TICKET, a_task
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter

CONFIG_TEXT = (
    "project:\n"
    "  name: demo\n"
    "languages: [python]\n"
    "git:\n"
    "  host: github\n"
    "  development-branch: develop\n"
    "project-management:\n"
    "  tool: none\n"
    "ai-tools:\n"
    "  - {id: claude-code, scope: project}\n"
    "modules:\n"
    "  tickets: true\n"
)

# The stand-in for graphify: one small graph in the folder it is given.
DRAW_SCRIPT = (
    "import sys\n"
    "from pathlib import Path\n"
    "graph = Path(sys.argv[1]) / '.graphify'\n"
    "graph.mkdir(exist_ok=True)\n"
    "(graph / 'graph.svg').write_text('<svg>' + sys.argv[1] + '</svg>', encoding='utf-8')\n"
)


def _git(root: Path, *arguments: str) -> str:
    command = ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *arguments]
    result = subprocess.run(command, cwd=root, check=True, capture_output=True, text=True, encoding="utf-8")
    return result.stdout.strip()


@pytest.fixture
def phase_project(tmp_path: Path) -> Path:
    """A Git project on ``develop``: two README folders, and a graph left in a folder that has no README."""
    root = tmp_path / "project"
    files = {
        "harness.yaml": CONFIG_TEXT,
        "README.md": "# Demo\n",
        "src/pkg/README.md": "# Pkg\n",
        "src/pkg/module.py": "VALUE = 1\n",
        "src/old/.graphify/graph.svg": "<svg></svg>\n",
    }
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    _git(root, "init", "-q", "-b", "develop")
    _git(root, "config", "user.name", "Test")
    _git(root, "config", "user.email", "test@example.com")
    _git(root, "config", "commit.gpgsign", "false")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "Start the project")
    return root


@pytest.fixture
def graph_files(phase_project: Path) -> Callable[[], List[str]]:
    """The code graphs that the branch of the graphs of P5 holds, none when the branch does not exist."""

    def listed() -> List[str]:
        if not _git(phase_project, "branch", "--list", "feature/code-graphs-p5"):
            return []
        names = _git(phase_project, "ls-tree", "-r", "--name-only", "feature/code-graphs-p5").splitlines()
        return sorted(name for name in names if ".graphify" in name)

    return listed


@pytest.fixture
def end_phase(phase_project: Path, tmp_path: Path) -> Callable[..., ExitCode]:
    """End P5 of the sample project with a stand-in graph drawer, its second ticket done only when ``done``."""
    script = tmp_path / "draw.py"
    script.write_text(DRAW_SCRIPT, encoding="utf-8")
    command: Tuple[str, ...] = (sys.executable, str(script), "{folder}")

    def ended(done: bool = True) -> ExitCode:
        facts = PhaseFacts(
            phase="P5",
            tickets=[TicketFacts(ticket="T5.01", done=True), TicketFacts(ticket="T5.02", done=done)],
        )

        class StandInReader(PhaseFactsReader):
            """Give the facts of the sample phase."""

            async def read(self, phase: str) -> PhaseFacts:
                return facts

        class StandInWriting(EfficiencyReportWriting):
            """Write no report, which needs an AI tool."""

            async def write(self, phase: str) -> ExitCode:
                return ExitCode.SUCCESS

        step = PhaseEnd(
            phase_project,
            reader=StandInReader(phase_project),
            writing=StandInWriting(phase_project),
            command=command,
        )
        return asyncio.run(step.end_phase("P5"))

    return ended


@pytest.fixture
def graph_hand_off(tmp_path: Path) -> Tuple[Path, TicketIntegration]:
    """A ticket whose one task owns, changes and hands off a source file and a code graph."""
    root = SampleRepository().create(tmp_path)
    changes = {"src/app.py": "VALUE = 1\n", "src/.graphify/graph.svg": "<svg></svg>\n"}
    task = a_task("K01", files=list(changes))
    recorder = JournalRecorder(root / ".git", TICKET)
    recorder.begin(list(changes), [task.model_dump(mode="json", by_alias=True)])
    folder = tmp_path / "progress"
    folder.mkdir()
    progress = TicketProgressFile(folder)
    progress.create()
    worktrees = WorktreeFolder(root, TICKET)
    worktree = asyncio.run(worktrees.create("K01"))
    for name, text in changes.items():
        (worktree.path / name).parent.mkdir(parents=True, exist_ok=True)
        (worktree.path / name).write_text(text, encoding="utf-8")
    handoff = asyncio.run(HandoffFile(root, TICKET).save(worktree, HandoffStatus.DONE))
    asyncio.run(worktrees.remove(worktree))
    recorder.task_started("K01")
    recorder.task_ended("K01", JournalTaskState.HANDED_OFF, handoff.patch)
    adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, [task])
    return root, TicketIntegration(root, TICKET, [task], recorder, progress, adapter)


@pytest.fixture
def spec_project(tmp_path: Path) -> CheckProject:
    """A project whose specification pages, written by hand, pass every check of the engine."""
    return CheckProject(tmp_path)


@pytest.fixture
def empty_project(tmp_path: Path) -> CheckProject:
    """A project with its ``harness.yaml`` and no specification page yet."""
    return CheckProject(tmp_path, populate=False)
