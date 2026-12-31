from __future__ import annotations

# Standard library imports
import json
import os
import sys
from pathlib import Path
from typing import ClassVar


class StandInAgent:
    """The process the stand-in AI tool starts: it prints the structured answer of a mock-up agent.

    Attributes:
        HTML_VARIABLE (ClassVar[str]): The variable that holds the HTML to answer.
        FAIL_VARIABLE (ClassVar[str]): The variable that, when set to ``1``, makes the agent fail.
        WRITE_VARIABLE (ClassVar[str]): The variable that names a file the agent writes in its folder.
    """

    HTML_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_HTML"
    FAIL_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_FAIL"
    WRITE_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_WRITE"

    ############################
    # Publicly Exposed Methods #
    ############################

    def main(self) -> int:
        sys.stdin.read()
        if os.environ.get(self.FAIL_VARIABLE) == "1":
            sys.stderr.write("The stand-in agent fails.\n")
            return 1
        written = os.environ.get(self.WRITE_VARIABLE)
        if written:
            Path(written).write_text("Written by the agent.\n", encoding="utf-8")
        answer = {"text": "", "result": {"status": "done", "html": os.environ.get(self.HTML_VARIABLE, "")}}
        sys.stdout.write(json.dumps(answer))
        sys.stdout.flush()
        return 0
