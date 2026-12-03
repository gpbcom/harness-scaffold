from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, Optional

# First-party imports
from bootstrap_harness.specs.spec_id_parser import SpecIdParser


class SpecIdIndex:
    """The specification pages of one repository, found by their IDs.

    Attributes:
        SPECS (Path): The folder of the specifications, relative to the root.
        SKIPPED (FrozenSet[Path]): The folders of ``SPECS`` that hold no specification page.
        SKIPPED_NAMES (FrozenSet[str]): The folder names that hold no specification page, wherever they are.
        root (Path): The resolved root of the repository.
        parser (SpecIdParser): Reads the ID of a page from its file name.
        found (Optional[Dict[str, Path]]): Every ID and its page, once the tree has been walked.
        logger (Logger): Logger instance.

    Notes:
        - The tree is walked once per index, so that checking every ID of a ticket costs one walk.
        - **The HTML mock-ups of ``04-ux/mockups/`` carry IDs in their names but are no specification**, so they
          are never indexed.
        - When two pages carry the same ID, the first one in sorted order is kept.
    """

    SPECS: ClassVar[Path] = Path("docs") / "specs"
    SKIPPED: ClassVar[FrozenSet[Path]] = frozenset({Path("04-ux") / "mockups"})
    SKIPPED_NAMES: ClassVar[FrozenSet[str]] = frozenset({"images", "_templates"})

    def __init__(self, root: Path, parser: Optional[SpecIdParser] = None, logger: Optional[Logger] = None) -> None:
        """Create the index of a repository.

        Args:
            root (Path): The root of the repository.
            parser (Optional[SpecIdParser]): Reads the IDs of the pages.
            logger (Optional[Logger]): Logger instance.
        """
        self.root = root.resolve()
        self.parser = parser if parser else SpecIdParser()
        self.found: Optional[Dict[str, Path]] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def pages(self) -> Dict[str, Path]:
        """Map every ID of ``docs/specs/`` to its page.

        Returns:
            Dict[str, Path]: Each canonical ID and its page, as an absolute path.
        """
        if self.found is not None:
            return self.found
        specs = self.root / self.SPECS
        self.logger.debug("Indexing the specification pages under %s.", specs)
        found: Dict[str, Path] = {}
        for folder, children, files in os.walk(specs):
            relative = Path(folder).relative_to(specs)
            children[:] = sorted(
                c for c in children if c not in self.SKIPPED_NAMES and relative / c not in self.SKIPPED
            )
            for name in sorted(files):
                spec_id = self.parser.id_of(Path(name))
                if spec_id and spec_id not in found:
                    found[spec_id] = Path(folder) / name
        self.found = found
        self.logger.info("Indexed %d specification IDs under %s.", len(found), specs)
        return found

    def resolve(self, spec_id: str) -> Optional[Path]:
        """Return the page of an ID.

        Args:
            spec_id (str): The ID, in any case and padding (``UC-F06-01`` and ``UC-F6-01`` are the same).

        Returns:
            Optional[Path]: The page, or ``None`` when the text is no ID or no page carries it.

        Notes:
            - Runs for every event: its outcome is logged by ``pages``.
        """
        key = self.parser.normalise(spec_id)
        return self.pages().get(key) if key else None
