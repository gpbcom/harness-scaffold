from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import Callable, Dict, List, Optional

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.call import OneShotAgent
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.call.verdict.stand_in_verdict import StandInVerdict
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class RecordingAiToolAdapter(StandInAiToolAdapter):
    """The stand-in adapter, which keeps each request and reports the tokens and cost it is told to.

    Attributes:
        requests (List[AgentRequest]): The request of each run that built its command.
        reported_tokens (Optional[List[CountEntry]]): The tokens of each answer, none by default.
        reported_cost_usd (Optional[float]): The cost of each answer, none by default.
    """

    def __init__(self, executable: Optional[str] = None) -> None:
        super().__init__(executable=executable)
        self.requests: List[AgentRequest] = []
        self.reported_tokens: Optional[List[CountEntry]] = None
        self.reported_cost_usd: Optional[float] = None

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        self.requests.append(request)
        return super()._headless_command(executable, request, model)

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        output = super().read_output(stdout, stderr, exit_code)
        return output.model_copy(update={"tokens": self.reported_tokens, "cost_usd": self.reported_cost_usd})


@pytest.fixture
def adapter() -> RecordingAiToolAdapter:
    return RecordingAiToolAdapter()


@pytest.fixture
def other_adapter() -> RecordingAiToolAdapter:
    return RecordingAiToolAdapter()


@pytest.fixture
def missing_adapter(tmp_path: Path) -> RecordingAiToolAdapter:
    return RecordingAiToolAdapter(executable=str(tmp_path / "no-such-tool"))


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = (tmp_path / "project").resolve()
    root.mkdir()
    (root / "README.md").write_text("# Sample\n", encoding="utf-8")
    return root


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
    root = (tmp_path / "sample répo").resolve()
    (root / "qa").mkdir(parents=True)
    git_of(root, "init", "--quiet")
    for name, value in (
        ("user.name", "Sample"),
        ("user.email", "sample@example.invalid"),
        ("commit.gpgsign", "false"),
        ("core.autocrlf", "false"),
    ):
        git_of(root, "config", name, value)
    (root / "README.md").write_text("# Sample\n", encoding="utf-8")
    (root / "qa" / "plan.md").write_text("# Plan\n", encoding="utf-8")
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


@pytest.fixture
def config_of() -> Callable[..., HarnessConfig]:
    def build(routing: Optional[Dict[str, str]] = None) -> HarnessConfig:
        data = {
            "project": {"name": "demo"},
            "languages": [],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": tool, "scope": "project"} for tool in ("gemini", "codex")],
            "modules": {"tickets": True},
        }
        if routing is not None:
            data["orchestrator"] = {"routing": dict(routing)}
        return HarnessConfig.model_validate(data)

    return build


@pytest.fixture
def journal_of(tmp_path: Path) -> Callable[[Path], CallJournal]:
    def build(root: Path) -> CallJournal:
        return CallJournal(root, home=tmp_path / "home")

    return build


@pytest.fixture
def requests_with_timeout(tmp_path: Path) -> Callable[[AgentKind, int], AgentRunRequestBuilder]:
    """Give a builder of requests whose catalogue is the shipped one, with one kind's timeout replaced."""

    def build(kind: AgentKind, timeout_s: int) -> AgentRunRequestBuilder:
        section = AppConfigFile().section(AgentRunRequestBuilder.SECTION)
        assert isinstance(section, dict)
        shipped = section["kinds"]
        assert isinstance(shipped, dict)
        entry = shipped[kind.value]
        assert isinstance(entry, dict)
        kinds = {**shipped, kind.value: {**entry, "timeout-s": timeout_s}}
        path = tmp_path / "app.yaml"
        path.write_text(yaml.safe_dump({AgentRunRequestBuilder.SECTION: {**section, "kinds": kinds}}), encoding="utf-8")
        return AgentRunRequestBuilder(AppConfigFile(path))

    return build


@pytest.fixture
def call_of(
    tmp_path: Path,
    project: Path,
    adapter: RecordingAiToolAdapter,
    other_adapter: RecordingAiToolAdapter,
    config_of: Callable[..., HarnessConfig],
    journal_of: Callable[[Path], CallJournal],
) -> Callable[..., OneShotAgent[StandInVerdict]]:
    """Give a builder of a call on the stand-in tools, with every shared folder under ``tmp_path``."""

    def build(
        script: str,
        kind: AgentKind = AgentKind.PLANNER,
        root: Optional[Path] = None,
        folder: Optional[Path] = None,
        task: str = "T9.77",
        brief: str = "Judge the plan. BRIEF-MARKER-5512",
        routing: Optional[Dict[str, str]] = None,
        tool: Optional[RecordingAiToolAdapter] = None,
        requests: Optional[AgentRunRequestBuilder] = None,
    ) -> OneShotAgent[StandInVerdict]:
        place = root if root is not None else project
        first = tool if tool is not None else adapter
        first.script = script
        other_adapter.script = script
        config = config_of(routing)
        credit = CreditCheck(CreditPolicy(), folder=tmp_path / "credits")
        return OneShotAgent(
            kind,
            task,
            brief,
            StandInVerdict,
            config,
            place,
            folder=folder,
            routing=AgentRouting(config, adapters={"gemini": first, "codex": other_adapter}),
            requests=requests,
            throttle=MachineThrottle(None, str(place), credit=credit, folder=tmp_path / "throttle"),
            credit=credit,
            journal=journal_of(place),
        )

    return build
