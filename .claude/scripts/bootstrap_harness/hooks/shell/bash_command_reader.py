from __future__ import annotations

# Standard library imports
import re
import shlex
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.hooks.models.shell_segment import ShellSegment


class BashCommandReader:
    r"""The reading of a Bash command line that the PreToolUse guards share: its lines and its simple commands.

    Attributes:
        HEREDOC (re.Pattern[str]): The start of a heredoc, with the word that ends it.
        CONTINUATION (re.Pattern[str]): A ``\`` at the end of a line, which joins it to the next.
        SEPARATORS (str): The characters that end a simple command: ``;``, ``&``, ``|`` and a new line.
        SUBSHELL_SEPARATORS (Tuple[str, ...]): The separators whose commands run in a subshell.
        QUOTED (re.Pattern[str]): A quoted string, single or double.
        logger (Logger): Logger instance.

    Notes:
        - The guards read a command as the shell does, so that neither a ``git commit`` written in a heredoc message
          nor a ``git -C <path> \`` split over two lines is misread.
        - **A command that cannot be read (an unbalanced quote) gives no segments at all**, and each guard decides
          what that means: ``guard_git.py`` keeps the session's folder, ``guard_role.py`` refuses it.
    """

    HEREDOC: ClassVar[re.Pattern[str]] = re.compile(r"(?<!<)<<-?(?!<)\s*['\"]?(\w+)['\"]?")
    CONTINUATION: ClassVar[re.Pattern[str]] = re.compile(r"\\\n")
    SEPARATORS: ClassVar[str] = ";&|\n"
    SUBSHELL_SEPARATORS: ClassVar[Tuple[str, ...]] = ("|", "|&", "&")
    QUOTED: ClassVar[re.Pattern[str]] = re.compile(r"'[^']*'|\"(?:[^\"\\]|\\.)*\"")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def logical(self, command: str) -> str:
        r"""Return the command as the shell reads its lines: heredoc bodies, comment lines and ``\`` line ends removed.

        Args:
            command (str): The command line.

        Returns:
            str: The command without its heredoc bodies and comment lines, each continued line joined to the next.

        Notes:
            A heredoc body is text (a message, a script) and a line continued by ``\`` is one line with the next.
        """
        lines: List[str] = []
        ending = ""
        for line in command.splitlines():
            if ending:
                if line.strip() == ending:
                    ending = ""
                continue
            heredoc = self.HEREDOC.search(line)
            if heredoc:
                ending = heredoc.group(1)
            if not line.lstrip().startswith("#"):
                lines.append(line)
        self.logger.debug("Read %d logical lines of %d.", len(lines), len(command.splitlines()))
        return self.CONTINUATION.sub("", "\n".join(lines))

    def code_of(self, command: str) -> str:
        """Return the command without heredoc bodies and quoted strings: they are text, not options.

        Args:
            command (str): The command line.

        Returns:
            str: The logical command, each quoted string replaced by ``''``.
        """
        return self.QUOTED.sub("''", self.logical(command))

    def segments(self, command: str) -> Optional[List[ShellSegment]]:
        """Return the simple commands of a command line, each with its words and whether it runs in the session.

        Args:
            command (str): The command line.

        Returns:
            Optional[List[ShellSegment]]: The simple commands, split on new lines, ``&&``, ``||``, ``;``, ``|`` and
            ``&``, or ``None`` when the command cannot be read (an unbalanced quote).
        """
        lexer = shlex.shlex(self.logical(command), posix=True, punctuation_chars=self.SEPARATORS + "<>")
        lexer.whitespace = " \t\r"
        lexer.whitespace_split = True
        lexer.commenters = ""
        try:
            tokens = list(lexer)
        except ValueError:
            self.logger.debug("The command cannot be read: an unbalanced quote.")
            return None
        segments: List[ShellSegment] = []
        words: List[str] = []
        piped = False
        for token in [*tokens, "\n"]:
            if not (set(token) <= set(self.SEPARATORS)):
                words.append(token)
                continue
            subshell = token.strip("\n") in self.SUBSHELL_SEPARATORS
            if words:
                segments.append(ShellSegment(words, not (piped or subshell)))
            words = []
            piped = token.strip("\n") in ("|", "|&")
        self.logger.debug("Read %d simple commands.", len(segments))
        return segments
