from __future__ import annotations

# Standard library imports
import json
import sys
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Sequence, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.extension.adapter.ai.availability.availability import ToolAvailability
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class StandInPersonaAdapter(AiToolAdapter):
    """A real adapter whose runs are child processes that record what they got and print the next answer.

    An answer that is a JSON object is the structured result of its run, any other text gives none, and
    ``UNREADABLE`` is an output the adapter cannot read. With ``writes``, each run also writes into its folder.
    """

    ID: ClassVar[str] = "claude-code"
    DISPLAY_NAME: ClassVar[str] = "Stand-in"
    EXECUTABLE: ClassVar[str] = sys.executable
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        {AdapterCapability.INSTRUCTIONS, AdapterCapability.AGENTS, AdapterCapability.HEADLESS}
    )
    FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]] = ()
    UNREADABLE: ClassVar[str] = "unreadable-output"
    CODE: ClassVar[str] = (
        "import json, os, sys\n"
        "folder = sys.argv[1]\n"
        "prompt = sys.stdin.read()\n"
        "def path(name):\n"
        "    return os.path.join(folder, name)\n"
        "with open(path('counter.txt'), encoding='utf-8') as handle:\n"
        "    count = int(handle.read() or '0')\n"
        "with open(path('answers.json'), encoding='utf-8') as handle:\n"
        "    answers = json.load(handle)\n"
        "with open(path('prompts.jsonl'), 'a', encoding='utf-8') as handle:\n"
        "    handle.write(json.dumps(prompt) + '\\n')\n"
        "with open(path('worktrees.jsonl'), 'a', encoding='utf-8') as handle:\n"
        "    handle.write(json.dumps(os.getcwd()) + '\\n')\n"
        "with open(path('counter.txt'), 'w', encoding='utf-8') as handle:\n"
        "    handle.write(str(count + 1))\n"
        "if os.path.exists(path('writes')):\n"
        "    with open('written.txt', 'w', encoding='utf-8') as handle:\n"
        "        handle.write('written')\n"
        "sys.stdout.write(answers[min(count, len(answers) - 1)])\n"
    )

    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True, writes: bool = False) -> None:
        super().__init__()
        self.answers: List[str] = list(answers)
        self.folder = folder
        self.headless = headless
        self.requests: List[AgentRequest] = []
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "answers.json").write_text(json.dumps(self.answers), encoding="utf-8")
        (folder / "counter.txt").write_text("0", encoding="utf-8")
        if writes:
            (folder / "writes").write_text("", encoding="utf-8")

    ############################
    # Internal Helpers Methods #
    ############################

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        return name

    def _tier_models(self) -> Dict[AgentTier, str]:
        return {AgentTier.STRONG: "stand-in", AgentTier.MID: "stand-in", AgentTier.LIGHT: "stand-in"}

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        self.requests.append(request)
        return HeadlessCommand(
            arguments=[sys.executable, "-c", self.CODE, str(self.folder)],
            working_folder=request.worktree,
            stdin_text=request.prompt,
        )

    def _lines(self, name: str) -> List[str]:
        path = self.folder / name
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]

    ############################
    # Publicly Exposed Methods #
    ############################

    def calls(self) -> int:
        return int((self.folder / "counter.txt").read_text(encoding="utf-8") or "0")

    def prompts(self) -> List[str]:
        return self._lines("prompts.jsonl")

    def worktrees(self) -> List[str]:
        return self._lines("worktrees.jsonl")

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        if stdout.strip() == self.UNREADABLE:
            raise SEAdapterOutputUnreadable(self.ID, "The output cannot be read.", "Run it again.")
        try:
            data = json.loads(stdout)
        except json.JSONDecodeError:
            data = None
        result = [JsonEntry(key=key, value=value) for key, value in data.items()] if isinstance(data, dict) else None
        return AgentOutput(text=stdout, result=result)

    def forbidden_actions(self) -> List[str]:
        return []

    async def check_available(self) -> ToolAvailability:
        return ToolAvailability(installed=True, version="1.0.0", headless=self.headless)
