from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Sequence, Tuple

# First-party imports
from hscaffold.model.module.spec.duplicate.pair.pair import DuplicatePair
from hscaffold.module.spec.duplicate.candidate.candidate import CandidatePairs
from hscaffold.module.spec.glossary.page.page import GlossaryPage
from hscaffold.module.spec.tree.tree import SpecTree


class PairProject:
    """A specifications folder in ``tmp_path`` of persona, entity, use case, business rule and glossary pages."""

    PERSONAS = "01-users/personas"
    CAPABILITY = "02-functional/f04-specifications"

    def __init__(self, tmp_path: Path) -> None:
        self.folder = tmp_path

    ############################
    # Internal Helpers Methods #
    ############################

    def _slug(self, name: str) -> str:
        """Give the end of a file name for a page name.

        Args:
            name (str): The name of the page.

        Returns:
            str: The name in lower case, with hyphens for spaces.
        """
        return name.lower().replace(" ", "-")

    ############################
    # Publicly Exposed Methods #
    ############################

    def write(self, relative: str, text: str) -> str:
        """Write a page below the specifications folder.

        Args:
            relative (str): The page, relative to the folder.
            text (str): Its content.

        Returns:
            str: The same path.
        """
        path = self.folder / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return relative

    def persona(self, number: int, name: str, body: str = "") -> str:
        """Write a persona page.

        Args:
            number (int): The number of its ID.
            name (str): Its name.
            body (str): What follows the title.

        Returns:
            str: The path of the page.
        """
        relative = f"{self.PERSONAS}/u{number:02d}-{self._slug(name)}.md"
        return self.write(relative, f"# 🧑 U{number:02d} {name}\n\n{body}")

    def entity(self, number: int, name: str, fields: Sequence[str] = ()) -> str:
        """Write an entity page, with a table of fields when some are given.

        Args:
            number (int): The number of its ID.
            name (str): Its name.
            fields (Sequence[str]): The names of its fields.

        Returns:
            str: The path of the page.
        """
        relative = f"{self.CAPABILITY}/data/e-f4-{number:02d}-{self._slug(name)}.md"
        rows = "".join(f"| `{field}` | Text |\n" for field in fields)
        section = f"## 🏷️ Fields\n\n| Field | Type |\n| --- | --- |\n{rows}" if fields else ""
        return self.write(relative, f"# 🗃️ E-F4-{number:02d} {name}\n\n{section}")

    def use_case(self, number: int, cited: Sequence[str]) -> str:
        """Write a use case page that cites some IDs.

        Args:
            number (int): The number of its ID.
            cited (Sequence[str]): The IDs it cites.

        Returns:
            str: The path of the page.
        """
        relative = f"{self.CAPABILITY}/use-cases/uc-f4-{number:02d}-step.md"
        return self.write(relative, f"# 📝 UC-F4-{number:02d} Step\n\nActors: {', '.join(cited)}.\n")

    def rule(self, number: int, cited: Sequence[str]) -> str:
        """Write a business rule page that cites some IDs.

        Args:
            number (int): The number of its ID.
            cited (Sequence[str]): The IDs it cites.

        Returns:
            str: The path of the page.
        """
        relative = f"{self.CAPABILITY}/business-rules/br-f4-{number:02d}-rule.md"
        return self.write(relative, f"# 📏 BR-F4-{number:02d} Rule\n\nApplies to: {', '.join(cited)}.\n")

    def glossary(self, rows: Sequence[Tuple[str, str]]) -> str:
        """Write the glossary page.

        Args:
            rows (Sequence[Tuple[str, str]]): The term and the aliases of each row.

        Returns:
            str: The path of the page.
        """
        table = "".join(f"| {term} | A thing. | {aliases} |\n" for term, aliases in rows)
        text = f"# Glossary\n\n| Term | Definition | Also called |\n| --- | --- | --- |\n{table}"
        return self.write(GlossaryPage.DEFAULT_PAGE, text)

    def tree(self) -> SpecTree:
        """Read every page of the folder.

        Returns:
            SpecTree: The tree with all its pages added.
        """
        tree = SpecTree(self.folder)
        for path in tree.paths():
            tree.add(path)
        return tree

    def finder(self) -> CandidatePairs:
        """Build the finder of the pairs of the folder.

        Returns:
            CandidatePairs: A finder with its default collaborators.
        """
        return CandidatePairs(self.tree())

    def candidates(self) -> List[DuplicatePair]:
        """Find the pairs among every page of the folder.

        Returns:
            List[DuplicatePair]: The pairs.
        """
        finder = self.finder()
        return finder.candidates(finder.tree.pages())
