from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# First-party imports
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class SameAnswerAdapter(StandInAiToolAdapter):
    """A stand-in AI tool that answers whether two pages describe the same thing.

    Attributes:
        SAME (ClassVar[str]): The script that answers that they are the same.
        DIFFERENT (ClassVar[str]): The script that answers that they are not.
        FAILING (ClassVar[str]): The script of a run that fails.
        OUTSIDE (ClassVar[str]): The script whose answer is not a yes or a no.
        PLAIN (ClassVar[str]): The script whose answer is no JSON object.
        MARK (ClassVar[str]): The text a page holds so that a script below tells it apart.
        SAME_WHEN_MARKED (ClassVar[str]): The script that says the same only when both pages hold ``MARK``.
        FAILING_WHEN_MARKED (ClassVar[str]): The script that fails when the pages hold ``MARK``, else says the same.
    """

    SAME: ClassVar[str] = "print('{\"same\": true}')"
    DIFFERENT: ClassVar[str] = "print('{\"same\": false}')"
    FAILING: ClassVar[str] = "raise SystemExit(1)"
    OUTSIDE: ClassVar[str] = 'print(\'{"same": "perhaps"}\')'
    PLAIN: ClassVar[str] = "print('I cannot tell.')"
    MARK: ClassVar[str] = "MARK-OF-THE-PAGE"
    SAME_WHEN_MARKED: ClassVar[str] = (
        f"import json, sys\nprint(json.dumps({{'same': sys.stdin.read().count('{MARK}') == 2}}))"
    )
    FAILING_WHEN_MARKED: ClassVar[str] = (
        f"import sys\nif '{MARK}' in sys.stdin.read():\n    raise SystemExit(1)\n{SAME}"
    )

    def __init__(self, script: str = SAME, executable: Optional[str] = None) -> None:
        super().__init__(script=script, executable=executable)
