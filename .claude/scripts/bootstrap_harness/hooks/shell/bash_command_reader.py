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
        PARENTHESES (str): The characters that open and close a subshell.
        PARENTHESIS_RUN (re.Pattern[str]): One parenthesis, or a run of other characters, of a separator token.
        logger (Logger): Logger instance.

    Notes:
        - The guards read a command as the shell does, so that neither a ``git commit`` written in a heredoc message
          nor a ``git -C <path> \`` split over two lines is misread.
        - **A command that cannot be read (an unbalanced quote) gives no segments at all**, and each guard decides
          what that means: ``guard_git.py`` keeps the session's folder, ``guard_role.py`` refuses it.
        - ``scoped_segments`` also tells the subshells ``( ... )`` apart, for ``guard_git.py`` only. **A command whose
          parentheses it cannot be sure of (one quoted or escaped alone, one left open or closed twice, a ``case``
          pattern) gives no scoped segments**, and the guard reads it with ``segments``, as the session's shell.
    """

    HEREDOC: ClassVar[re.Pattern[str]] = re.compile(r"(?<!<)<<-?(?!<)\s*['\"]?(\w+)['\"]?")
    CONTINUATION: ClassVar[re.Pattern[str]] = re.compile(r"\\\n")
    SEPARATORS: ClassVar[str] = ";&|\n"
    SUBSHELL_SEPARATORS: ClassVar[Tuple[str, ...]] = ("|", "|&", "&")
    QUOTED: ClassVar[re.Pattern[str]] = re.compile(r"'[^']*'|\"(?:[^\"\\]|\\.)*\"")
    PARENTHESES: ClassVar[str] = "()"
    PARENTHESIS_RUN: ClassVar[re.Pattern[str]] = re.compile(r"[()]|[^()]+")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _tokens(self, command: str, punctuation: str) -> Optional[List[str]]:
        """Return the words and separators of a command line, as the shell reads its lines.

        Args:
            command (str): The command line.
            punctuation (str): The characters the lexer reads as tokens of their own.

        Returns:
            Optional[List[str]]: The tokens, quotes removed, or ``None`` when a quote is unbalanced.
        """
        lexer = shlex.shlex(self.logical(command), posix=True, punctuation_chars=punctuation)
        lexer.whitespace = " \t\r"
        lexer.whitespace_split = True
        lexer.commenters = ""
        try:
            tokens = list(lexer)
        except ValueError:
            self.logger.debug("The command cannot be read: an unbalanced quote.")
            return None
        self.logger.debug("Read %d tokens.", len(tokens))
        return tokens

    def _bare_parentheses(self, text: str) -> List[str]:
        """Return the parentheses of a command line that are neither quoted nor escaped, in their order.

        Args:
            text (str): The logical command line.

        Returns:
            List[str]: Each ``(`` and ``)`` the shell reads as one.
        """
        found: List[str] = []
        quote = ""
        escaped = False
        for char in text:
            if escaped:
                escaped = False
            elif char == "\\" and quote != "'":
                escaped = True
            elif quote:
                quote = "" if char == quote else quote
            elif char in "'\"":
                quote = char
            elif char in self.PARENTHESES:
                found.append(char)
        self.logger.debug("The command holds %d bare parentheses.", len(found))
        return found

    def _split_parentheses(self, tokens: List[str], punctuation: str) -> List[str]:
        """Return the tokens with each parenthesis of a separator token as a token of its own.

        Args:
            tokens (List[str]): The tokens of the lexer.
            punctuation (str): The characters the lexer read as tokens of their own.

        Returns:
            List[str]: The tokens, ``)&&`` read as ``)`` and ``&&``, ``<(`` as ``<`` and ``(``.
        """
        split: List[str] = []
        for token in tokens:
            if token and set(token) <= set(punctuation) and set(token) & set(self.PARENTHESES):
                split += self.PARENTHESIS_RUN.findall(token)
            else:
                split.append(token)
        self.logger.debug("Split %d tokens into %d.", len(tokens), len(split))
        return split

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
        """Return the simple commands of a command line, each with its words, its shell and whether a pipe feeds it.

        Args:
            command (str): The command line.

        Returns:
            Optional[List[ShellSegment]]: The simple commands, split on new lines, ``&&``, ``||``, ``;``, ``|`` and
            ``&``, or ``None`` when the command cannot be read (an unbalanced quote).
        """
        tokens = self._tokens(command, self.SEPARATORS + "<>")
        if tokens is None:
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
                segments.append(ShellSegment(words, not (piped or subshell), (), piped))
            words = []
            piped = token.strip("\n") in ("|", "|&")
        self.logger.debug("Read %d simple commands.", len(segments))
        return segments

    def scoped_segments(self, command: str) -> Optional[List[ShellSegment]]:
        """Return the simple commands of a command line, each with the subshells ``( ... )`` it runs in.

        Args:
            command (str): The command line.

        Returns:
            Optional[List[ShellSegment]]: The simple commands, split as ``segments`` splits them and on each
            parenthesis, or ``None`` when the command's parentheses cannot be read with certainty.

        Notes:
            - A ``(`` that starts a command opens a subshell: its commands carry its number in their ``scope``, and the
              words after its ``)`` (a redirection) run in no shell of their own.
            - A ``(`` inside a command (``$(...)``, ``<(...)``, ``NAME=(...)``) opens a subshell too, whose commands
              come before the command that holds it; that command keeps the whole of it in one word, as ``$(pwd)``.
            - **A parenthesis quoted or escaped alone reads as a bare one to the lexer**, so a command whose bare
              parentheses differ from the lexer's is ``None``, and so is one with a ``case`` pattern, whose ``)``
              closes no subshell: a subshell is never closed where the shell does not close it.
        """
        punctuation = self.SEPARATORS + "<>" + self.PARENTHESES
        tokens = self._tokens(command, punctuation)
        if tokens is None:
            return None
        tokens = self._split_parentheses(tokens, punctuation)
        parentheses = [token for token in tokens if token in ("(", ")")]
        if parentheses != self._bare_parentheses(self.logical(command)) or "case" in tokens:
            self.logger.debug("The parentheses of the command cannot be read with certainty.")
            return None
        segments: List[ShellSegment] = []
        words: List[str] = []
        piped = False
        tail = False
        scope: List[int] = []
        frames: List[Tuple[List[str], bool, bool, int]] = []
        opened = 0
        for index, token in enumerate([*tokens, "\n"]):
            if token == "(":
                opened += 1
                frames.append((words, piped, tail, index))
                scope.append(opened)
                words, piped, tail = [], False, False
            elif token == ")":
                if not frames:
                    self.logger.debug("A parenthesis closes no subshell.")
                    return None
                if words:
                    segments.append(ShellSegment(words, not (piped or tail), tuple(scope), piped))
                outer, piped, tail, start = frames.pop()
                scope.pop()
                words = [*outer[:-1], outer[-1] + " ".join(tokens[start : index + 1])] if outer else []
                tail = tail or not outer
            elif set(token) <= set(self.SEPARATORS):
                subshell = token.strip("\n") in self.SUBSHELL_SEPARATORS
                if words:
                    segments.append(ShellSegment(words, not (piped or subshell or tail), tuple(scope), piped))
                words, tail = [], False
                piped = token.strip("\n") in ("|", "|&")
            else:
                words.append(token)
        if frames:
            self.logger.debug("A subshell is left open.")
            return None
        self.logger.debug("Read %d simple commands in %d subshells.", len(segments), opened)
        return segments
