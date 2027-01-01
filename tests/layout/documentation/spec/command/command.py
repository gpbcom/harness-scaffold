from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional, Set

# First-party imports
from hscaffold.command.hscaffold import HscaffoldCommand
from tests.layout.documentation.manual.help.tree import CommandTree


class EngineCommands:
    """The commands and groups the engine's own Typer application registers.

    Notes:
        A name is the words that follow ``hscaffold``: the words after a command that is no group are its arguments.
    """

    WORD: ClassVar[re.Pattern[str]] = re.compile(r"[a-z][a-z-]*(?![\w./])")
    TYPED: ClassVar[re.Pattern[str]] = re.compile(r"(?:^|\$ |: |\()hscaffold ([a-z][^\"`)\]]*)")

    def __init__(self) -> None:
        entries = CommandTree(HscaffoldCommand().application(), HscaffoldCommand.NAME).entries()
        self.names: Set[str] = {entry.path.partition(" ")[2] for entry in entries} - {""}
        self.groups: Set[str] = {name.rsplit(" ", 1)[0] for name in self.names if " " in name}

    def _words(self, text: str) -> List[str]:
        words: List[str] = []
        for word in text.split():
            if not self.WORD.fullmatch(word.rstrip(":,;.")):
                break
            words.append(word.rstrip(":,;."))
        return words

    def unknown(self, text: str) -> Optional[str]:
        """Return the command a text names after ``hscaffold`` when the engine has none of that name, else ``None``."""
        words = self._words(text)
        for length in range(1, len(words) + 1):
            name = " ".join(words[:length])
            if name not in self.names:
                return name
            if name not in self.groups:
                return None
        return None

    def in_span(self, span: str) -> Optional[str]:
        return self.unknown(span[len("hscaffold ") :]) if span.startswith("hscaffold ") else None

    def in_example(self, line: str) -> List[str]:
        found = (self.unknown(typed) for typed in self.TYPED.findall(line.strip()))
        return [name for name in found if name is not None]
