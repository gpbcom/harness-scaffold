from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.model.module.qa.scenario.text.text import SpecText
from hscaffold.module.qa.scenario.exception import SEScenarioSpecUnreadable
from hscaffold.module.spec.exception import SESpecPageUnreadable
from hscaffold.module.spec.tree.tree import SpecTree


class SpecSource:
    """The specification items of a folder, their IDs and their text, read through ``SpecTree``.

    Attributes:
        folder (Path): The specifications folder.
        tree (Optional[SpecTree]): The tree of the folder, built on first use.
        logger (Logger): The logger of the source.

    Notes:
        - **No page's text is logged**, only counts and the folder.
    """

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the source of a folder.

        Args:
            folder (Path): The specifications folder.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder
        self.tree: Optional[SpecTree] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self) -> SpecTree:
        """Build the tree of the folder once, with every page added.

        Returns:
            SpecTree: The tree.

        Raises:
            SEScenarioSpecUnreadable: If the folder is missing or is no folder, or a page cannot be read.
        """
        if self.tree is not None:
            return self.tree
        if not self.folder.is_dir():
            self.logger.error("The specifications folder %s is missing or is no folder.", self.folder)
            raise SEScenarioSpecUnreadable(
                f"The specifications folder {self.folder} is missing or is no folder.",
                "Give the folder of the specifications.",
            )
        tree = SpecTree(self.folder)
        try:
            for path in tree.paths():
                tree.add(path)
        except SESpecPageUnreadable as error:
            self.logger.error("A specification page below %s cannot be read.", self.folder)
            raise SEScenarioSpecUnreadable(
                f"A specification page below {self.folder} cannot be read.",
                "Restore the page as UTF-8 text.",
            ) from error
        self.tree = tree
        self.logger.debug("Read %d specification pages.", len(tree.documents))
        return tree

    ############################
    # Publicly Exposed Methods #
    ############################

    def known_ids(self) -> List[str]:
        """List the IDs of the pages of the folder.

        Returns:
            List[str]: The distinct IDs, sorted.

        Raises:
            SEScenarioSpecUnreadable: If the folder is missing or is no folder, or a page cannot be read.
        """
        tree = self._read()
        found = sorted({spec_id for spec_id in (tree.id_of(page) for page in tree.pages()) if spec_id})
        self.logger.debug("Found %d specification IDs.", len(found))
        return found

    def texts(self, spec_ids: Sequence[str]) -> List[SpecText]:
        """Give the text of the pages that carry each ID.

        Args:
            spec_ids (Sequence[str]): The IDs.

        Returns:
            List[SpecText]: The text of each ID that has a page, in the order of ``spec_ids``, the pages sorted by
                relative path and joined with a line break. An ID with no page, or with blank pages only, is left out.

        Raises:
            SEScenarioSpecUnreadable: If the folder is missing or is no folder, or a page cannot be read.
        """
        tree = self._read()
        found: List[SpecText] = []
        for spec_id in spec_ids:
            holders = sorted(tree.holders(spec_id), key=lambda page: page.relative)
            if not holders:
                continue
            text = "\n".join("\n".join(page.lines) for page in holders)
            if not text.strip():
                self.logger.warning("The pages of %s hold no text, so it is left out.", spec_id)
                continue
            found.append(SpecText(spec_id=spec_id, text=text))
        self.logger.debug("Gave the text of %d of %d IDs.", len(found), len(spec_ids))
        return found
