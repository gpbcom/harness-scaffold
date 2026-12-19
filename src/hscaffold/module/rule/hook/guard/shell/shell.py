from __future__ import annotations

# Standard library imports
import re
import shlex
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple


class ShellCommandReader:
    r"""Read a shell command line as its simple commands, each a list of words.

    Attributes:
        HEREDOC (ClassVar[re.Pattern[str]]): The start of a here-document, with the word that ends it.
        CONTINUATION (ClassVar[re.Pattern[str]]): A ``\`` at the end of a line, which joins it to the next.
        SEPARATORS (ClassVar[str]): The characters that end a simple command.
        SETTING (ClassVar[re.Pattern[str]]): A ``NAME=value`` word.
        SHELLS (ClassVar[Tuple[str, ...]]): The shells whose ``-c`` text is read in place of the wrapper.
        WRAPPERS (ClassVar[Dict[str, Tuple[str, ...]]]): The wrappers dropped, with their options that take a value.
        logger (Logger): The logger of the reader.

    Notes:
        - **A text the reader is unsure of gives ``None``**, so that a guard refuses it: an unbalanced quote, an
          unclosed here-document or substitution, and a closing quote glued to a letter or a digit (``'a'b``).
        - **The text of a command is never logged**, only counts.
    """

    HEREDOC: ClassVar[re.Pattern[str]] = re.compile(r"(?<!<)<<-?(?!<)\s*['\"]?(\w+)['\"]?")
    CONTINUATION: ClassVar[re.Pattern[str]] = re.compile(r"\\\n")
    SEPARATORS: ClassVar[str] = ";&|\n"
    SETTING: ClassVar[re.Pattern[str]] = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
    SHELLS: ClassVar[Tuple[str, ...]] = ("bash", "sh", "zsh")
    WRAPPERS: ClassVar[Dict[str, Tuple[str, ...]]] = {
        "env": ("-u", "-C", "-S", "--unset", "--chdir"),
        "command": (),
        "exec": ("-a",),
        "nohup": (),
        "time": ("-f", "-o", "--format", "--output"),
        "sudo": ("-u", "-g", "-h", "-p", "-C", "-D", "-R", "-T", "-U", "-r", "-t"),
    }

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _logical(self, text: str) -> Optional[str]:
        r"""Return the text without here-document bodies, comment lines and ``\`` line ends.

        Args:
            text (str): The shell text.

        Returns:
            Optional[str]: The logical text, or ``None`` when a here-document is never closed.
        """
        lines: List[str] = []
        ending = ""
        for line in text.splitlines():
            if ending:
                if line.strip() == ending:
                    ending = ""
                continue
            heredoc = self.HEREDOC.search(line)
            if heredoc:
                ending = heredoc.group(1)
            if not line.lstrip().startswith("#"):
                lines.append(line)
        if ending:
            self.logger.debug("A here-document is not closed.")
            return None
        return self.CONTINUATION.sub("", "\n".join(lines))

    def _closing(self, text: str, start: int) -> Optional[int]:
        """Find the parenthesis that closes a substitution.

        Args:
            text (str): The shell text.
            start (int): The index just after the opening ``$(``.

        Returns:
            Optional[int]: The index of the closing parenthesis, or ``None`` when there is none.
        """
        depth = 1
        quote = ""
        index = start
        while index < len(text):
            char = text[index]
            if quote == "'":
                quote = "" if char == "'" else quote
            elif char == "\\":
                index += 1
            elif char in "'\"":
                quote = char if not quote else ("" if quote == char else quote)
            elif not quote and char == "(":
                depth += 1
            elif not quote and char == ")":
                depth -= 1
                if depth == 0:
                    return index
            index += 1
        self.logger.debug("No closing parenthesis found.")
        return None

    def _scan(self, text: str) -> Optional[Tuple[str, List[str]]]:
        """Replace the substitutions, sub-shell brackets and comments of a text.

        Args:
            text (str): The logical text.

        Returns:
            Optional[Tuple[str, List[str]]]: The text with each substitution replaced by a word and each bracket
            by ``;``, and the texts found inside the substitutions, or ``None`` when a quote or a substitution is
            not closed.
        """
        out: List[str] = []
        inner: List[str] = []
        quote = ""
        index = 0
        while index < len(text):
            char = text[index]
            following = text[index + 1] if index + 1 < len(text) else ""
            if quote and char == quote and following.isalnum():
                self.logger.debug("A closing quote is followed by a word: the text is unsure.")
                return None
            if quote == "'":
                quote = "" if char == "'" else quote
                out.append(char)
            elif char == "\\":
                out.append(text[index : index + 2])
                index += 1
            elif char == "$" and following == "(":
                end = self._closing(text, index + 2)
                if end is None:
                    self.logger.debug("A substitution is not closed.")
                    return None
                inner.append(text[index + 2 : end])
                out.append("x")
                index = end
            elif char == "`":
                end = text.find("`", index + 1)
                if end < 0:
                    self.logger.debug("A backquote is not closed.")
                    return None
                inner.append(text[index + 1 : end].replace("\\`", "`"))
                out.append("x")
                index = end
            elif char in "'\"":
                quote = char if not quote else ("" if quote == char else quote)
                out.append(char)
            elif quote:
                out.append(char)
            elif char in "()":
                out.append(";")
            elif char == "#" and (not out or out[-1] in " \t\n;&|"):
                end = text.find("\n", index)
                index = len(text) if end < 0 else end - 1
            else:
                out.append(char)
            index += 1
        if quote:
            self.logger.debug("A quote is not closed.")
            return None
        return "".join(out), inner

    def _words(self, text: str) -> Optional[List[List[str]]]:
        """Split a scanned text into simple commands.

        Args:
            text (str): The text, with no substitution left.

        Returns:
            Optional[List[List[str]]]: The words of each simple command, or ``None`` when shlex cannot read it.
        """
        lexer = shlex.shlex(text, posix=True, punctuation_chars=self.SEPARATORS + "<>")
        lexer.whitespace = " \t\r"
        lexer.whitespace_split = True
        lexer.commenters = ""
        try:
            tokens = list(lexer)
        except ValueError:
            self.logger.debug("The text cannot be read: an unbalanced quote.")
            return None
        commands: List[List[str]] = []
        words: List[str] = []
        for token in [*tokens, "\n"]:
            if set(token) <= set(self.SEPARATORS):
                if words:
                    commands.append(words)
                words = []
            else:
                words.append(token)
        return commands

    def _unwrapped(self, words: List[str]) -> List[str]:
        """Drop the wrappers of a simple command, keeping its leading settings.

        Args:
            words (List[str]): The words of the command.

        Returns:
            List[str]: The settings, then the command without its wrappers.
        """
        settings: List[str] = []
        rest = list(words)
        while rest:
            if self.SETTING.match(rest[0]):
                settings.append(rest.pop(0))
            elif Path(rest[0]).name in self.WRAPPERS:
                valued = self.WRAPPERS[Path(rest.pop(0)).name]
                while rest and rest[0].startswith("-") and rest[0] != "-":
                    option = rest.pop(0)
                    if option in valued and rest:
                        rest.pop(0)
            else:
                break
        self.logger.debug("Kept %d settings and %d words.", len(settings), len(rest))
        return settings + rest

    def _shell_text(self, words: List[str]) -> Optional[str]:
        """Find the text a shell is given with ``-c``.

        Args:
            words (List[str]): The words of a simple command, with no wrapper.

        Returns:
            Optional[str]: The text, an empty string when the command is a shell with ``-c`` and no text, or
            ``None`` when it is not such a command.
        """
        if not words or Path(words[0]).name not in self.SHELLS:
            return None
        self.logger.debug("Looked for the text of a shell in %d words.", len(words))
        index = 1
        while index < len(words) and words[index].startswith("-") and words[index] != "-":
            option = words[index]
            index += 1
            if not option.startswith("--") and "c" in option:
                return words[index] if index < len(words) else ""
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def commands(self, text: str) -> Optional[List[List[str]]]:
        """Read a shell text as its simple commands.

        Args:
            text (str): The shell text.

        Returns:
            Optional[List[List[str]]]: The words of each simple command, in order, or ``None`` when the text cannot
            be read.

        Notes:
            - Leading ``NAME=value`` settings stay the first words of their command.
            - The text of ``bash``, ``sh`` or ``zsh`` with ``-c`` is read in place of the wrapper.
            - The commands inside ``$( )``, backquotes and ``( )`` are read too, before the one that holds them.
        """
        logical = self._logical(text)
        scanned = self._scan(logical) if logical is not None else None
        if scanned is None:
            return None
        outer = self._words(scanned[0])
        if outer is None:
            return None
        result: List[List[str]] = []
        for part in scanned[1]:
            read = self.commands(part)
            if read is None:
                return None
            result.extend(read)
        for words in outer:
            plain = self._unwrapped(words)
            shell_text = self._shell_text(plain)
            if shell_text is None:
                result.append(plain)
                continue
            read = self.commands(shell_text)
            if read is None:
                return None
            result.extend(read)
        self.logger.debug("Read %d simple commands.", len(result))
        return result
