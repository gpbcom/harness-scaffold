from __future__ import annotations

# Standard library imports
import json
import sys
from pathlib import Path
from typing import ClassVar


class StandInAgent:
    """The agent that answers like Claude Code's JSON output, so CI runs without a paid call.

    Attributes:
        NAME (ClassVar[str]): The file name of the executable.
        INPUT_TOKENS (ClassVar[int]): The input tokens each answer reports.
        OUTPUT_TOKENS (ClassVar[int]): The output tokens each answer reports.
        COST_USD (ClassVar[float]): The cost in USD each answer reports.
        RESULT (ClassVar[str]): The one JSON line each answer prints.
        SOURCE (ClassVar[str]): The Python source of the stand-in.
    """

    NAME: ClassVar[str] = "claude"
    INPUT_TOKENS: ClassVar[int] = 1200
    OUTPUT_TOKENS: ClassVar[int] = 300
    COST_USD: ClassVar[float] = 0.0105
    RESULT: ClassVar[str] = json.dumps(
        {
            "type": "result",
            "subtype": "success",
            "is_error": False,
            "result": "stand-in",
            "usage": {"input_tokens": INPUT_TOKENS, "output_tokens": OUTPUT_TOKENS},
            "total_cost_usd": COST_USD,
        }
    )
    SOURCE: ClassVar[str] = f"import sys\n\nsys.stdin.buffer.read()\nprint({RESULT!r})\n"

    ############################
    # Publicly Exposed Methods #
    ############################

    def write(self, folder: Path) -> Path:
        """Write the executable stand-in.

        Args:
            folder (Path): The folder that receives the executable.

        Returns:
            Path: The executable.
        """
        script = folder / self.NAME
        script.write_text(f"#!{sys.executable}\n{self.SOURCE}", encoding="utf-8")
        script.chmod(0o755)
        return script
