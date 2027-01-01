from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from tests.layout.documentation.spec.command.command import EngineCommands
from tests.layout.documentation.spec.key.key import ConfigKeys
from tests.layout.documentation.spec.page.page import SpecPage


class SpecDrift:
    """Judge the names one specification page writes: paths, commands and configuration keys."""

    PREFIXES: ClassVar[Tuple[str, ...]] = ("src/hscaffold/", "tests/", "packaging/")
    SKIPPED: ClassVar[re.Pattern[str]] = re.compile(r"[\s<*$]|\.\.\.")
    BRACES: ClassVar[re.Pattern[str]] = re.compile(r"\{([^{}]*)\}")

    def __init__(self, commands: EngineCommands, keys: ConfigKeys, root: Path = SpecPage.ROOT) -> None:
        self.commands = commands
        self.keys = keys
        self.root = root

    def _expanded(self, path: str) -> List[str]:
        braces = self.BRACES.search(path)
        if braces is None:
            return [path]
        head, tail = path[: braces.start()], path[braces.end() :]
        return [name for part in braces.group(1).split(",") for name in self._expanded(f"{head}{part.strip()}{tail}")]

    def _missing_path(self, span: str) -> bool:
        if not span.startswith(self.PREFIXES) or self.SKIPPED.search(self.BRACES.sub("", span)):
            return False
        return any(not (self.root / name.split("::")[0]).exists() for name in self._expanded(span))

    def _unknown_name(self, span: str) -> Optional[str]:
        command = self.commands.in_span(span)
        if command is not None:
            return f"hscaffold {command}"
        if self._missing_path(span):
            return span
        return self.keys.unknown(span)

    def _listed(self, name: str, listed: List[str]) -> bool:
        return any(name == entry or name.startswith(f"{entry} ") for entry in listed)

    def findings(self, page: SpecPage) -> List[str]:
        """Return ``page:line name`` for each name the page writes that the code does not have."""
        if page.wholly_unbuilt():
            return []
        found = [(number, self._unknown_name(span)) for number, span in page.spans()]
        found += [
            (number, f"hscaffold {name}")
            for number, line in page.example_lines()
            for name in self.commands.in_example(line)
        ]
        listed = page.unbuilt_names()
        return [
            f"{page.path.relative_to(self.root).as_posix()}:{number} {name}"
            for number, name in found
            if name is not None and not self._listed(name, listed)
        ]

    def stale(self, page: SpecPage) -> List[str]:
        """Return the names the page marks as not built yet that the code does have."""
        return [
            f"{page.path.relative_to(self.root).as_posix()} {name}"
            for name in page.unbuilt_names()
            if self._unknown_name(name) is None
        ]
