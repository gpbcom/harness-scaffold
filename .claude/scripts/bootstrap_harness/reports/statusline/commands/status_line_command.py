from __future__ import annotations

# Standard library imports
import json
import subprocess
import sys
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.statusline.status_line_builder import StatusLineBuilder


class StatusLineCommand(HarnessCommand):
    """The command ``statusline.py``: the status line of Claude Code, read from its JSON on stdin.

    Attributes:
        builder (StatusLineBuilder): The builder of the line.
        logger (Logger): Logger instance.

    Notes:
        The status line of Claude Code (``statusLine`` of ``.claude/settings.json``), read from the JSON on stdin.

        It shows the branch, the tickets open in the checkout, the counts of the board and the model, from git and from the
        local board cache ``.git/erp/board.json``, and never waits for GitHub. It always exits 0.

        Usage: ``python3 .claude/scripts/reports/statusline.py < payload.json``.
        - **It always exits 0 and always prints one line**: a failure to read git or the board shows as
          ``🔀 SimpleERP · status line: <ErrorName>``, since a status line that fails would show nothing.
    """  # noqa: E501

    def __init__(self, builder: Optional[StatusLineBuilder] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            builder (Optional[StatusLineBuilder]): The builder of the line.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.builder = builder if builder else StatusLineBuilder()

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Print the status line of the payload on stdin.

        Args:
            argv (List[str]): Unused: Claude Code passes its payload on stdin.

        Returns:
            int: Always 0.
        """
        try:
            payload = json.loads(sys.stdin.read() or "{}")
            known: JsonTypes.Object = payload if isinstance(payload, dict) else {}
            print(self.builder.line(known))
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            self.logger.info("The status line failed with %s.", type(error).__name__)
            print(f"🔀 SimpleERP · status line: {type(error).__name__}")
        return 0
