from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class StandInAnalystAdapter(StandInAiToolAdapter):
    """A stand-in AI tool that logs each prompt it receives, then answers with a report or fails.

    Attributes:
        ANALYST_SCRIPT (ClassVar[str]): The Python source of the process.
        WRITTEN_FILE (ClassVar[str]): The file the process makes when it is told to write.
        log (Path): The folder that holds the prompt and the working folder of each run.
        answer (Optional[str]): The report answered as ``{"report": <answer>}``.
        raw (Optional[str]): Text printed as it is, instead of the report answer.
        requests (List[AgentRequest]): The request of each run that built its command.
        logger (Logger): Logger instance.

    Notes:
        - With neither ``answer`` nor ``raw`` the process exits with a failure.
    """

    ANALYST_SCRIPT: ClassVar[str] = """\
import os
import sys
from pathlib import Path

prompt = sys.stdin.read()
log = Path({log!r})
log.mkdir(parents=True, exist_ok=True)
number = len(list(log.glob("prompt-*.txt")))
(log / f"prompt-{{number}}.txt").write_text(prompt, encoding="utf-8")
(log / f"folder-{{number}}.txt").write_text(os.getcwd(), encoding="utf-8")
if {writes!r}:
    Path({written!r}).write_text("made up", encoding="utf-8")
if {fail!r}:
    sys.exit(1)
sys.stdout.write({output!r})
"""
    WRITTEN_FILE: ClassVar[str] = "made-up.txt"

    def __init__(
        self,
        log: Path,
        answer: Optional[str] = None,
        raw: Optional[str] = None,
        writes: bool = False,
        logger: Optional[Logger] = None,
    ) -> None:
        output = raw
        if output is None and answer is not None:
            output = json.dumps({"report": answer})
        script = self.ANALYST_SCRIPT.format(
            log=str(log), writes=writes, written=self.WRITTEN_FILE, fail=output is None, output=output or ""
        )
        super().__init__(script=script)
        self.logger = logger if logger else getLogger(__name__)
        self.log = log
        self.answer = answer
        self.raw = raw
        self.requests: List[AgentRequest] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        self.requests.append(request)
        return super()._headless_command(executable, request, model)

    def _logged(self, prefix: str) -> List[str]:
        files = sorted(self.log.glob(f"{prefix}-*.txt"), key=lambda path: int(path.stem.rsplit("-", 1)[1]))
        return [path.read_text(encoding="utf-8") for path in files]

    ############################
    # Publicly Exposed Methods #
    ############################

    def prompts(self) -> List[str]:
        """Read the prompts received, in order, empty when the tool never ran."""
        return self._logged("prompt")

    def folders(self) -> List[Path]:
        """Give the folder each run worked in, in order."""
        return [Path(folder) for folder in self._logged("folder")]
