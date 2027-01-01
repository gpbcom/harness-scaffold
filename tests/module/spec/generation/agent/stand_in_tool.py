from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.model.extension.adapter.ai.availability.availability import ToolAvailability
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.headless.command.variable.variable import EnvironmentVariable
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.contract.ai.fake.tool import FakeAiToolAdapter
from tests.module.spec.generation.agent.stand_in_agent import StandInAgent


class StandInGenerationTool(FakeAiToolAdapter):
    """An AI tool whose agents write or review pages, through a real process in the request's worktree.

    Attributes:
        REPOSITORY_ROOT (ClassVar[Path]): The root of the repository, so that the process can import the stand-in.
        calls (Path): The file where every agent appends the line ``<kind> <task id>``.
        invent (Optional[str]): A statement the writer adds to each page.
        refuse (Optional[str]): The statement the reviewer refuses.
        touch_record (bool): Whether the writer edits the record.
        commit (bool): Whether the writer commits its changes.
        fail (Optional[str]): ``writer`` or ``reviewer``: the kind of agent whose run fails.
        bare (bool): Whether the reviewer answers no verdict. Set after construction, ``False`` by default.
        extra (Optional[str]): The statement of a further page the writer makes, after construction.
        ledger_only (bool): Whether the writer leaves every further page untouched, after construction.
        stray (Optional[str]): The path of a further file the writer appends to, after construction.
        block (Optional[str]): ``writer`` or ``reviewer``: the kind of agent that answers it is blocked, after
            construction.
        scribble (bool): Whether the reviewer writes a file, after construction.
        requests (List[AgentRequest]): The request of each run that built its command.
    """

    REPOSITORY_ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]

    def __init__(
        self,
        calls: Path,
        invent: Optional[str] = None,
        refuse: Optional[str] = None,
        touch_record: bool = False,
        commit: bool = False,
        fail: Optional[str] = None,
    ) -> None:
        super().__init__()
        self.calls = calls
        self.invent = invent
        self.refuse = refuse
        self.touch_record = touch_record
        self.commit = commit
        self.fail = fail
        self.bare = False
        self.extra: Optional[str] = None
        self.ledger_only = False
        self.stray: Optional[str] = None
        self.block: Optional[str] = None
        self.scribble = False
        self.requests: List[AgentRequest] = []

    def _environment(self, request: AgentRequest) -> Dict[str, str]:
        kind = "writer" if AgentTool.WRITE in request.tools else "reviewer"
        agent = StandInAgent
        values = {
            agent.KIND_VARIABLE: kind,
            agent.TASK_VARIABLE: request.task_id,
            agent.CALLS_VARIABLE: str(self.calls),
            agent.TOUCH_VARIABLE: "1" if self.touch_record else "0",
            agent.COMMIT_VARIABLE: "1" if self.commit else "0",
            agent.BARE_VARIABLE: "1" if self.bare else "0",
            agent.LEDGER_ONLY_VARIABLE: "1" if self.ledger_only else "0",
            agent.SCRIBBLE_VARIABLE: "1" if self.scribble else "0",
        }
        optional = {
            agent.INVENT_VARIABLE: self.invent,
            agent.REFUSE_VARIABLE: self.refuse,
            agent.FAIL_VARIABLE: self.fail,
            agent.EXTRA_VARIABLE: self.extra,
            agent.STRAY_VARIABLE: self.stray,
            agent.BLOCK_VARIABLE: self.block,
        }
        values.update({name: value for name, value in optional.items() if value is not None})
        return values

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        self.requests.append(request)
        code = (
            f"import sys; sys.path.insert(0, {str(self.REPOSITORY_ROOT)!r}); "
            "from tests.module.spec.generation.agent.stand_in_agent import StandInAgent; "
            "sys.exit(StandInAgent().main())"
        )
        return HeadlessCommand(
            arguments=[sys.executable, "-c", code],
            environment=[
                EnvironmentVariable(name=key, value=value) for key, value in self._environment(request).items()
            ],
            working_folder=request.worktree,
            stdin_text=request.prompt,
        )

    def _resolve_executable(self) -> Optional[str]:
        return sys.executable

    async def check_available(self) -> ToolAvailability:
        return ToolAvailability(installed=True, version="1.0.0", headless=True)
