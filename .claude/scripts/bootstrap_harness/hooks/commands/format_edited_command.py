from __future__ import annotations

# Standard library imports
import json
import sys
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.hooks.formatting.edited_file_formatter import EditedFileFormatter


class FormatEditedCommand(HarnessCommand):
    """The PostToolUse hook ``format_edited.py``: format only the edited file, with its language's formatter (TKT-13).

    Attributes:
        formatter (EditedFileFormatter): Formats the file.
        logger (Logger): Logger instance.

    Notes:
        The PostToolUse hook of SimpleERP on file edits: format only the edited file, with its language's formatter
        (TKT-13).

        The formatters are listed in ``.claude/hooks/formatters.json``, of the edited file's work tree, else beside this
        hook. A missing tool or a formatter not ready skips the file.

        Usage: Claude Code runs it after ``Edit``, ``Write`` and ``MultiEdit``, with the payload on stdin: ``python3
        .claude/hooks/format_edited.py``. It exits 0 when the file is formatted or skipped, and 2, with the formatter's
        output on stderr, when the formatter fails.

        It exits 0 when the file is formatted or skipped, and 2, with the formatter's output on stderr, when the
        formatter fails: Claude Code then shows the agent what to fix.
    """

    def __init__(self, formatter: Optional[EditedFileFormatter] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            formatter (Optional[EditedFileFormatter]): Formats the file. Defaults to one whose fallback catalogue is
                ``.claude/hooks/formatters.json`` of the repository.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        fallback = self.REPOSITORY / ".claude" / "hooks" / "formatters.json"
        self.formatter = formatter if formatter else EditedFileFormatter(fallback)

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Format the file of the payload on stdin.

        Args:
            argv (List[str]): The arguments of the hook, unused.

        Returns:
            int: The exit code of the hook.
        """
        try:
            payload = json.load(sys.stdin)
        except ValueError:
            self.logger.debug("No payload to read.")
            return 0
        outcome = self.formatter.format_edited(payload)
        if outcome.message is not None:
            print(outcome.message, file=sys.stderr)
        return outcome.code
