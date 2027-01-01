from __future__ import annotations

# Standard library imports
import json
import sys
from pathlib import Path
from typing import ClassVar, Optional, Sequence

# First-party imports
from hscaffold.model.extension.adapter.ai.availability.availability import ToolAvailability
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.headless.command.variable.variable import EnvironmentVariable
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.contract.ai.fake.tool import FakeAiToolAdapter


class StandInDrawingTool(FakeAiToolAdapter):
    """An AI tool whose real process answers one page per call, and may write a file of the project.

    Attributes:
        CODE (ClassVar[str]): The program the tool starts.
        pages (Sequence[str]): The page of each call, the last one repeated. An empty list makes every run fail.
        counter (Path): The file, outside the project, that counts the calls.
        extra (str): A file the agent writes, relative to its working folder, none when empty.
    """

    CODE: ClassVar[str] = """
import json, os, sys
from pathlib import Path

sys.stdin.read()
counter = Path(os.environ["STAND_IN_COUNTER"])
number = int(counter.read_text(encoding="utf-8")) if counter.exists() else 0
counter.write_text(str(number + 1), encoding="utf-8")
extra = os.environ["STAND_IN_EXTRA"]
if extra:
    Path(extra).parent.mkdir(parents=True, exist_ok=True)
    Path(extra).write_text("written by the agent", encoding="utf-8")
pages = json.loads(os.environ["STAND_IN_PAGES"])
if not pages:
    sys.exit(1)
page = pages[min(number, len(pages) - 1)]
sys.stdout.write(json.dumps({"text": "", "result": {"status": "done", "page": page}}))
"""

    def __init__(self, pages: Sequence[str], counter: Path, extra: str = "") -> None:
        super().__init__()
        self.pages = list(pages)
        self.counter = counter
        self.extra = extra

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        return HeadlessCommand(
            arguments=[sys.executable, "-c", self.CODE],
            environment=[
                EnvironmentVariable(name="STAND_IN_PAGES", value=json.dumps(self.pages)),
                EnvironmentVariable(name="STAND_IN_COUNTER", value=str(self.counter)),
                EnvironmentVariable(name="STAND_IN_EXTRA", value=self.extra),
            ],
            working_folder=request.worktree,
            stdin_text=request.prompt,
        )

    def _resolve_executable(self) -> Optional[str]:
        return sys.executable

    def calls(self) -> int:
        return int(self.counter.read_text(encoding="utf-8")) if self.counter.exists() else 0

    async def check_available(self) -> ToolAvailability:
        return ToolAvailability(installed=True, version="1.0.0", headless=True)
