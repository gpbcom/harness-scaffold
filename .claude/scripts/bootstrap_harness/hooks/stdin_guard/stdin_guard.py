from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import PurePosixPath
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.hooks.models.pre_tool_use_decision import PreToolUseDecision
from bootstrap_harness.hooks.models.shell_segment import ShellSegment
from bootstrap_harness.hooks.pre_tool_use_guard import PreToolUseGuard
from bootstrap_harness.hooks.shell.bash_command_reader import BashCommandReader
from bootstrap_harness.models.json_types import JsonTypes


class StdinGuard(PreToolUseGuard):
    """The PreToolUse guard of a Bash ``cat`` that waits on standard input: refused before it runs (TKT-5).

    Attributes:
        PROGRAM (str): The program that reads its standard input when it is given no file.
        STDIN_OPERAND (str): The operand that names standard input.
        KEYWORDS (Tuple[str, ...]): The shell words that may come before a command's program.
        SHELLS (Tuple[str, ...]): The shells whose ``-c`` argument is a command line of its own.
        STDIN_CAT_REASON (str): The refusal of a ``cat`` that waits on standard input.
        reader (BashCommandReader): Reads the simple commands of a command line.
        logger (Logger): Logger instance.

    Notes:
        - **The Bash tool's standard input is a socket that never closes**, so a ``cat`` that reads it waits until the
          tool's timeout. On 2027-01-01 two implementers of T9.50 each began a command with ``cat > .scratch_k10.py
          2>/dev/null;`` or ``cat > /dev/null &&``, before the heredoc they meant, and each lost 10 minutes (L-220).
        - A simple command waits when its program is ``cat`` (after the assignments and the keywords before it), it
          is given no file, or ``-``, among its operands (options and redirections such as ``> x``, ``>> x`` and
          ``2>/dev/null`` are none), it reads no ``<``, ``<<`` or ``<<<`` input, and no pipe feeds it. A number right
          before a redirection is its descriptor. The ``-c`` argument of a shell is read as a command line of its own.
        - It judges every caller, the main session included: nobody types into that socket. A heredoc body and a
          quoted text are no commands, and a command that cannot be read (an unbalanced quote) gives no decision.
    """

    PROGRAM: ClassVar[str] = "cat"
    STDIN_OPERAND: ClassVar[str] = "-"
    KEYWORDS: ClassVar[Tuple[str, ...]] = ("!", "do", "elif", "else", "if", "then", "time", "until", "while", "{")
    SHELLS: ClassVar[Tuple[str, ...]] = ("bash", "sh", "zsh")
    STDIN_CAT_REASON: ClassVar[str] = (
        "This cat has no file, no < input and no pipe, so it reads the Bash tool's standard input, which never closes, and waits until the 10-minute timeout. "  # noqa: E501
        "Write the file with a heredoc (cat > file <<'EOF' ... EOF) or with the Write tool (TKT-5)."
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.reader = BashCommandReader()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _text(self, source: JsonTypes.Object, key: str) -> str:
        """Return a string value of an object, or an empty string.

        Args:
            source (JsonTypes.Object): The object.
            key (str): The key.

        Returns:
            str: The value when it is a string, else an empty string.
        """
        value = source.get(key)
        return value if isinstance(value, str) else ""

    def _redirection(self, word: str) -> bool:
        """Tell whether a word is a redirection operator, whose next word is its file or descriptor.

        Args:
            word (str): The word.

        Returns:
            bool: True for ``>``, ``>>``, ``&>``, ``>&``, ``>|``, ``<``, ``<<``, ``<<<`` and the like.
        """
        return bool(word) and set(word) <= set("<>&|") and bool(set(word) & set("<>"))

    def _program(self, words: List[str]) -> Tuple[str, List[str]]:
        """Return the program of a simple command and the words after it.

        Args:
            words (List[str]): The words of the simple command.

        Returns:
            Tuple[str, List[str]]: The program's file name, a subshell's ``(`` removed, and its arguments; an
            empty name when the command has no program.
        """
        index = 0
        while index < len(words) and (words[index] in self.KEYWORDS or self._assignment(words[index])):
            index += 1
        if index == len(words):
            return "", []
        return PurePosixPath(words[index].strip("()")).name, words[index + 1 :]

    def _assignment(self, word: str) -> bool:
        """Tell whether a word assigns a variable before the program, as ``NAME=value``.

        Args:
            word (str): The word.

        Returns:
            bool: True when the part before its first ``=`` is a shell name.
        """
        name = word.split("=", 1)[0]
        return "=" in word and name.replace("_", "a").isalnum() and not name[:1].isdigit()

    def _waits(self, segment: ShellSegment) -> bool:
        """Tell whether a simple command is a ``cat`` that reads the tool's standard input.

        Args:
            segment (ShellSegment): The simple command.

        Returns:
            bool: True when it is a ``cat`` with no file (or ``-``), no input redirection and no pipe feeding it.
        """
        program, arguments = self._program(segment.words)
        if program != self.PROGRAM or segment.piped_in:
            return False
        operands: List[str] = []
        options = True
        index = 0
        while index < len(arguments):
            word = arguments[index]
            if self._redirection(word):
                if "<" in word:
                    self.logger.debug("A cat reads a redirected input.")
                    return False
                index += 2
                continue
            if word.isdigit() and index + 1 < len(arguments) and self._redirection(arguments[index + 1]):
                index += 1
                continue
            if options and word == "--":
                options = False
            elif not (options and word.startswith("-") and word != self.STDIN_OPERAND):
                operands.append(word)
            index += 1
        self.logger.debug("A cat has %d operands.", len(operands))
        return not operands or self.STDIN_OPERAND in operands

    def _any_waits(self, segments: List[ShellSegment]) -> bool:
        """Tell whether a command line holds a ``cat`` that reads the tool's standard input.

        Args:
            segments (List[ShellSegment]): The simple commands of the command line.

        Returns:
            bool: True when one of them, or one in the ``-c`` command line of a shell, waits.
        """
        for segment in segments:
            words = segment.words
            if self._waits(segment):
                return True
            if words and PurePosixPath(words[0]).name in self.SHELLS and "-c" in words[:-1]:
                inner = self.reader.segments(words[words.index("-c") + 1])
                if inner and self._any_waits(inner):
                    return True
        return False

    ############################
    # Publicly Exposed Methods #
    ############################

    def decide(self, payload: JsonTypes.Object) -> Optional[PreToolUseDecision]:
        """Judge one Bash call against the rule that no ``cat`` waits on the tool's standard input.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload Claude Code sends on stdin.

        Returns:
            Optional[PreToolUseDecision]: A ``deny`` decision, or ``None`` to leave the call to the other guards.
        """
        if not isinstance(payload, dict) or self._text(payload, "tool_name") != "Bash":
            return None
        raw_input = payload.get("tool_input")
        command = self._text(raw_input, "command") if isinstance(raw_input, dict) else ""
        segments = self.reader.segments(command)
        if segments and self._any_waits(segments):
            self.logger.info("A cat that waits on standard input: refused.")
            return PreToolUseDecision("deny", self.STDIN_CAT_REASON)
        self.logger.debug("The stdin guard has no decision.")
        return None
