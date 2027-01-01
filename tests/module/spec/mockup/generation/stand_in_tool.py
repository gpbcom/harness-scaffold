from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.extension.adapter.ai.availability.availability import ToolAvailability
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.headless.command.variable.variable import EnvironmentVariable
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.contract.ai.fake.tool import FakeAiToolAdapter
from tests.module.spec.mockup.generation.stand_in_agent import StandInAgent


class StandInMockupTool(FakeAiToolAdapter):
    """An AI tool that always answers the HTML it was built with, or fails, through a real process.

    Attributes:
        REPOSITORY_ROOT (ClassVar[Path]): The root of the repository, so that the process can import the stand-in.
        html (str): The HTML the agent answers.
        fail (bool): Whether the agent exits with an error and no answer.
        writes (str): The file the agent writes in its folder before it answers, empty for none.
        requests (List[AgentRequest]): The request of each run that built its command.
    """

    REPOSITORY_ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]

    def __init__(self, html: str, fail: bool = False, writes: str = "") -> None:
        super().__init__()
        self.html = html
        self.fail = fail
        self.writes = writes
        self.requests: List[AgentRequest] = []

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        self.requests.append(request)
        code = (
            f"import sys; sys.path.insert(0, {str(self.REPOSITORY_ROOT)!r}); "
            "from tests.module.spec.mockup.generation.stand_in_agent import StandInAgent; "
            "sys.exit(StandInAgent().main())"
        )
        return HeadlessCommand(
            arguments=[sys.executable, "-c", code],
            environment=[
                EnvironmentVariable(name=StandInAgent.HTML_VARIABLE, value=self.html),
                EnvironmentVariable(name=StandInAgent.FAIL_VARIABLE, value="1" if self.fail else "0"),
                EnvironmentVariable(name=StandInAgent.WRITE_VARIABLE, value=self.writes),
            ],
            working_folder=request.worktree,
            stdin_text=request.prompt,
        )

    def _resolve_executable(self) -> Optional[str]:
        return sys.executable

    async def check_available(self) -> ToolAvailability:
        return ToolAvailability(installed=True, version="1.0.0", headless=True)
