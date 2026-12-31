from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.module.ticket.agent.agent import TicketAgent
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class RecordingAdapter(StandInAiToolAdapter):
    """A stand-in adapter that keeps each request it is asked to run."""

    DRAFT_SCRIPT: ClassVar[str] = 'print(\'{"delivers": "- The models.", "criteria": "- They validate."}\')'

    def __init__(self, script: str = DRAFT_SCRIPT) -> None:
        super().__init__(script=script)
        self.requests: List[AgentRequest] = []

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        self.requests.append(request)
        return super()._headless_command(executable, request, model)


def config_of(tools: List[Dict[str, JsonValue]]) -> HarnessConfig:
    return HarnessConfig.model_validate(
        {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": tools,
        }
    )


@pytest.fixture
def config() -> HarnessConfig:
    return config_of([{"id": "claude-code", "scope": "project"}])


@pytest.fixture
def config_without_tools() -> HarnessConfig:
    return config_of([])


@pytest.fixture
def config_with_two_tools() -> HarnessConfig:
    return config_of([{"id": "codex", "scope": "project"}, {"id": "claude-code", "scope": "project"}])


@pytest.fixture
def template(tmp_path: Path) -> Path:
    path = tmp_path / "template.md"
    path.write_text("Write the plan of {{ticket}} with {{topic}}.", encoding="utf-8")
    return path


@pytest.fixture
def echo_script() -> str:
    return "import sys, json\nprint(json.dumps({'delivers': sys.stdin.read(), 'criteria': '- It reads.'}))"


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """A project in no Git checkout, apart from the shared folders and the files of the stand-in."""
    root = (tmp_path / "project").resolve()
    root.mkdir()
    return root


@pytest.fixture
def journal_of(tmp_path: Path) -> Callable[[Path], CallJournal]:
    def build(root: Path) -> CallJournal:
        return CallJournal(root, home=tmp_path / "home")

    return build


@pytest.fixture
def agent_of(tmp_path: Path, journal_of: Callable[[Path], CallJournal]) -> Callable[..., TicketAgent]:
    """Give a builder of the ticket agent, with every shared folder under ``tmp_path``."""

    def build(root: Path, adapter: Optional[AiToolAdapter] = None) -> TicketAgent:
        credit = CreditCheck(CreditPolicy(), folder=tmp_path / "credits")
        return TicketAgent(
            root,
            adapter,
            journal=journal_of(root),
            throttle=MachineThrottle(None, str(root), credit=credit, folder=tmp_path / "throttle"),
            credit=credit,
        )

    return build


@pytest.fixture
def git_of() -> Callable[..., str]:
    def git(folder: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=folder, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout.strip()

    return git


@pytest.fixture
def git_project(tmp_path: Path, git_of: Callable[..., str]) -> Path:
    root = (tmp_path / "sample project").resolve()
    root.mkdir()
    git_of(root, "init", "--quiet")
    for name, value in (
        ("user.name", "Sample"),
        ("user.email", "sample@example.invalid"),
        ("commit.gpgsign", "false"),
        ("core.autocrlf", "false"),
    ):
        git_of(root, "config", name, value)
    (root / "README.md").write_text("# Sample\n", encoding="utf-8")
    git_of(root, "add", "--all")
    git_of(root, "commit", "--quiet", "--message", "Start")
    return root


@pytest.fixture
def runs_file(tmp_path: Path) -> Path:
    return tmp_path / "runs.txt"


@pytest.fixture
def folders_of_runs(runs_file: Path) -> Callable[[], List[Path]]:
    """Give the folder each started agent process worked in, one per run."""

    def read() -> List[Path]:
        if not runs_file.exists():
            return []
        return [Path(line) for line in runs_file.read_text(encoding="utf-8").splitlines()]

    return read


@pytest.fixture
def script_of(runs_file: Path) -> Callable[..., str]:
    """Give a builder of a tool script that notes its folder, runs ``before``, then prints the reply of its run.

    The last reply is printed again by every later run.
    """

    def build(*replies: str, before: str = "") -> str:
        return (
            "import os\n"
            "from pathlib import Path\n"
            f"runs = Path({str(runs_file)!a})\n"
            "with runs.open('a', encoding='utf-8') as stream:\n"
            "    stream.write(os.getcwd() + '\\n')\n"
            "count = len(runs.read_text(encoding='utf-8').splitlines())\n"
            f"{before}\n"
            f"replies = {list(replies)!a}\n"
            "print(replies[min(count, len(replies)) - 1])\n"
        )

    return build
