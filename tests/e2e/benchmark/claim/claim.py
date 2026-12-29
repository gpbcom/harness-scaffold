from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# Third-party imports
import yaml

# First-party imports
from tests.e2e.benchmark.score.matrix import ScoreMatrix


class ClaimCheck:
    """Finds the lines of the documentation that claim what no result shows (REQ-T11-06, criterion 4; D46).

    Attributes:
        WORDING (str): The regular expression of the wording of a claim.
        CONTENDERS (Tuple[str, ...]): The contenders checked whether or not the data names them.
        DATA (str): The path, from the root, of the data naming the contenders of the benchmark.
        SUBJECT (str): The contender whose claims a result can show.
        EXCLUDED (Tuple[str, ...]): The path prefixes, from the root, whose pages are not checked.
        SKIPPED (Tuple[str, ...]): The folder names whose pages are never read.
        ROOT_PAGES (Tuple[str, ...]): The pages directly under the root, beside the READMEs.
        root (Path): The root of the documentation.
    """

    WORDING: ClassVar[str] = r"\b(?:beats?|outperforms?|better than|wins against)\b"
    CONTENDERS: ClassVar[Tuple[str, ...]] = ("bmad", "openspec")
    DATA: ClassVar[str] = "docs/benchmark/benchmark.yaml"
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

    def contenders(self) -> List[str]:
        """List the names a claim can be made over.

        Returns:
            List[str]: ``CONTENDERS`` and the id and name of every contender of ``DATA`` but the subject, casefolded,
            sorted and once each.

        Raises:
            ValueError: When the data is no mapping, or its ``contenders`` is no list of mappings.
        """
        names = set(self.CONTENDERS)
        data = self.root / self.DATA
        if data.is_file():
            document = yaml.safe_load(data.read_text(encoding="utf-8"))
            entries = document.get("contenders") if isinstance(document, dict) else None
            if not isinstance(entries, list) or not all(isinstance(entry, dict) for entry in entries):
                raise ValueError(f"{self.DATA} must be a mapping whose contenders are a list of mappings.")
            for entry in entries:
                if entry.get("id") != self.SUBJECT:
                    names.update(str(entry[key]) for key in ("id", "name") if entry.get(key))
        return sorted({name.casefold() for name in names})

    def pattern(self) -> str:
        """Build the regular expression of a claim, to match case-insensitively.

        Returns:
            str: The wording of a claim and a contender on the same line, in either order.
        """
        longest = sorted(self.contenders(), key=len, reverse=True)
        named = "|".join(rf"\b{re.escape(name)}\b" for name in longest)
        return rf"{self.WORDING}.*(?:{named})|(?:{named}).*{self.WORDING}"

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
        pattern = re.compile(self.pattern(), re.IGNORECASE)
        for page in self.pages():
            lines = page.read_text(encoding="utf-8").splitlines()
            for number, line in enumerate(lines, start=1):
                if pattern.search(line) and not self._shown(line, matrix):
                    claims.append(f"{page.relative_to(self.root).as_posix()}:{number}")
        return sorted(claims)
