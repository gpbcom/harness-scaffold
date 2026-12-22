from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class StandInAnalystAdapter(StandInAiToolAdapter):
    """A stand-in AI tool that logs each prompt it receives, then answers with a given text or fails.

    Attributes:
        ANALYST_SCRIPT (ClassVar[str]): The Python source of the process.
        log (Path): The folder that holds one file for each prompt received.
        answer (Optional[str]): The text printed, ``None`` for a tool that exits with a failure.
        logger (Logger): Logger instance.
    """

    ANALYST_SCRIPT: ClassVar[str] = """\
import sys
from pathlib import Path

prompt = sys.stdin.read()
log = Path({log!r})
log.mkdir(parents=True, exist_ok=True)
number = len(list(log.glob("prompt-*.txt")))
(log / f"prompt-{{number}}.txt").write_text(prompt, encoding="utf-8")
if {fail!r}:
    sys.exit(1)
sys.stdout.write({answer!r})
"""

    def __init__(self, log: Path, answer: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        super().__init__(script=self.ANALYST_SCRIPT.format(log=str(log), fail=answer is None, answer=answer or ""))
        self.logger = logger if logger else getLogger(__name__)
        self.log = log
        self.answer = answer

    def prompts(self) -> List[str]:
        """Read the prompts received, in order, empty when the tool never ran."""
        files = sorted(self.log.glob("prompt-*.txt"), key=lambda path: int(path.stem.rsplit("-", 1)[1]))
        return [path.read_text(encoding="utf-8") for path in files]
