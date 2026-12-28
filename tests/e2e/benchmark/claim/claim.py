from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from tests.e2e.benchmark.score.matrix import ScoreMatrix


class ClaimCheck:
    """Finds the lines of the documentation that claim what no result shows (REQ-T11-06, criterion 4; D46).

    Attributes:
        PATTERN (str): The case-insensitive regular expression of a claim: the wording of one and a contender on the
            same line.
        SUBJECT (str): The contender whose claims a result can show.
        EXCLUDED (Tuple[str, ...]): The path prefixes, from the root, whose pages are not checked.
        SKIPPED (Tuple[str, ...]): The folder names whose pages are never read.
        ROOT_PAGES (Tuple[str, ...]): The pages directly under the root, beside the READMEs.
        root (Path): The root of the documentation.
    """

    PATTERN: ClassVar[str] = (
        r"\b(?:beats?|outperforms?|better than|wins against)\b.*\b(?:bmad|openspec)\b"
        r"|\b(?:bmad|openspec)\b.*\b(?:beats?|outperforms?|better than|wins against)\b"
    )
    SUBJECT: ClassVar[str] = "harness-scaffold"
    EXCLUDED: ClassVar[Tuple[str, ...]] = ("docs/specs/", "docs/tickets/")
    SKIPPED: ClassVar[Tuple[str, ...]] = (".git", ".venv", "node_modules", ".graphify", "__pycache__")
    ROOT_PAGES: ClassVar[Tuple[str, ...]] = ("CHANGELOG.md",)

    def __init__(self, root: Path) -> None:
        """Create the check of the documentation under a root.

        Args:
            root (Path): The root of the documentation.
        """
        self.root = root

    ############################
    # Internal Helpers Methods #
    ############################

    def _checked(self, page: Path) -> bool:
        """Say whether a path is a page to check.

        Args:
            page (Path): A path under the root.

        Returns:
            bool: Whether it is a file outside the skipped folders and the excluded prefixes.
        """
        relative = page.relative_to(self.root)
        if set(relative.parts[:-1]) & set(self.SKIPPED):
            return False
        return not relative.as_posix().startswith(self.EXCLUDED) and page.is_file()

    def _shown(self, line: str, matrix: Optional[ScoreMatrix]) -> bool:
        """Say whether the result shows what a claim says.

        Args:
            line (str): The line holding the claim.
            matrix (Optional[ScoreMatrix]): The result, ``None`` when there is none.

        Returns:
            bool: Whether the line names, by id or title, a criterion the subject wins.
        """
        if matrix is None:
            return False
        said = line.casefold()
        return any(
            row.criterion.id.casefold() in said or row.criterion.title.casefold() in said
            for row in matrix.rows
            if row.winner == self.SUBJECT
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def pages(self) -> List[Path]:
        """List the pages of the documentation.

        Returns:
            List[Path]: Every ``README.md`` under the root, every Markdown file under its ``docs`` and every file of
            ``ROOT_PAGES`` directly under the root, sorted, once each.
        """
        found = set(self.root.rglob("README.md")) | set((self.root / "docs").rglob("*.md"))
        found |= {self.root / name for name in self.ROOT_PAGES}
        return sorted(page for page in found if self._checked(page))

    def claims(self, matrix: Optional[ScoreMatrix]) -> List[str]:
        """Find the claims the result does not show.

        Args:
            matrix (Optional[ScoreMatrix]): The result, ``None`` when there is none, so that every claim is found.

        Returns:
            List[str]: ``<path from the root>:<line number>`` of each such line, sorted.
        """
        claims: List[str] = []
        for page in self.pages():
            lines = page.read_text(encoding="utf-8").splitlines()
            for number, line in enumerate(lines, start=1):
                if re.search(self.PATTERN, line, re.IGNORECASE) and not self._shown(line, matrix):
                    claims.append(f"{page.relative_to(self.root).as_posix()}:{number}")
        return sorted(claims)
