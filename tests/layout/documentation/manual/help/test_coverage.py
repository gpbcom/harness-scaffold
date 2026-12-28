from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.command.hscaffold import HscaffoldCommand
from tests.layout.documentation.manual.help.entry import HelpEntry
from tests.layout.documentation.manual.help.tree import CommandTree


class TestManualHelpCoverage:
    FOLDER: ClassVar[Path] = Path(__file__).resolve().parents[5] / "docs" / "manual"
    ENTRIES: ClassVar[List[HelpEntry]] = CommandTree(HscaffoldCommand().application(), HscaffoldCommand.NAME).entries()

    def _pages_holding(self, path: str) -> Dict[str, str]:
        pattern = re.compile(re.escape(path) + r"(?![\w-])")
        found: Dict[str, str] = {}
        for page in sorted(self.FOLDER.glob("*.md")):
            if page.name == "README.md":
                continue
            text = page.read_text(encoding="utf-8")
            if pattern.search(text):
                found[page.name] = text
        return found

    @pytest.mark.parametrize("entry", ENTRIES, ids=lambda entry: entry.path.replace(" ", "-"))
    def test_every_command_appears_in_the_manual(self, entry: HelpEntry) -> None:
        assert self._pages_holding(entry.path), f"No page of the manual holds the command '{entry.path}'."

    @pytest.mark.parametrize("entry", ENTRIES, ids=lambda entry: entry.path.replace(" ", "-"))
    def test_every_option_appears_beside_its_command(self, entry: HelpEntry) -> None:
        pages = self._pages_holding(entry.path)
        missing = [
            option
            for option in entry.options
            if not any(re.search(rf"(?<![\w-]){re.escape(option)}(?![\w-])", text) for text in pages.values())
        ]
        assert missing == [], f"Options of '{entry.path}' missing: {missing}. Pages holding the command: {list(pages)}."
