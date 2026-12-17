from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Mapping, Optional

# First-party imports
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.engine.managed.override.merge.exception import SEMergeBaseUnreadable
from hscaffold.engine.managed.override.merge.folder import MergeBaseFolder
from hscaffold.engine.managed.override.merge.merge import ThreeWayMerge
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.engine.managed.merge.merge import FileMerge
from hscaffold.model.engine.managed.override.enums import OverrideMode
from hscaffold.model.engine.managed.override.override import Override


class UpgradeMerge:
    """Find the three-way overrides of a scope and merge each with its base and the engine's new render.

    Attributes:
        scope_root (Path): The root folder of the scope.
        overrides (OverrideFolder): The overrides folder of the scope.
        bases (MergeBaseFolder): The folder of the merge bases of the scope.
        merge (ThreeWayMerge): The three-way merge.
        logger (Logger): Logger instance.

    Notes:
        - ``merges`` only reads, and ``save_missing_bases`` writes only the bases folder.
        - **No content of a file is logged.**
    """

    def __init__(
        self,
        scope_root: Path,
        overrides: Optional[OverrideFolder] = None,
        bases: Optional[MergeBaseFolder] = None,
        merge: Optional[ThreeWayMerge] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the merge step of a scope.

        Args:
            scope_root (Path): The root folder of the scope.
            overrides (Optional[OverrideFolder]): The overrides folder, a new one when ``None``.
            bases (Optional[MergeBaseFolder]): The bases folder, a new one when ``None``.
            merge (Optional[ThreeWayMerge]): The three-way merge, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.scope_root = scope_root
        self.overrides = overrides if overrides else OverrideFolder(scope_root)
        self.bases = bases if bases else MergeBaseFolder(scope_root)
        self.merge = merge if merge else ThreeWayMerge()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _normalised(self, text: str) -> str:
        """Normalise the line ends of a text to a line feed.

        Args:
            text (str): The text.

        Returns:
            str: The text with line feed line ends.
        """
        return text.replace("\r\n", "\n").replace("\r", "\n")

    def _parsable(self, path: str, content: str) -> bool:
        """Tell whether the text of an override can be merged for its file type.

        Args:
            path (str): The managed file's path.
            content (str): The text of the override.

        Returns:
            bool: ``False`` for a ``.json`` file whose override is not valid JSON, which is warned about.
        """
        if not path.lower().endswith(".json"):
            return True
        try:
            json.loads(content)
        except ValueError:
            self.logger.warning("Skipped the merge of %s, whose override is not valid JSON.", path)
            return False
        return True

    def _three_way(self, path: str) -> Optional[Override]:
        """Read the override of a path and keep it only when it is three-way.

        Args:
            path (str): The managed file's path.

        Returns:
            Optional[Override]: The override, or ``None`` when absent, not three-way or invalid.
        """
        try:
            override = self.overrides.read(path)
        except SEOverrideInvalid:
            self.logger.warning("Skipped the override of %s, which is invalid.", path)
            return None
        if override is None:
            return None
        match override.mode:
            case OverrideMode.THREE_WAY:
                return override
            case _:
                self.logger.debug("The override of %s is not three-way.", path)
                return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def merges(self, raw: Mapping[str, str]) -> List[FileMerge]:
        """Merge each three-way override with its base and the new raw render.

        Args:
            raw (Mapping[str, str]): The raw render of the scope, by path.

        Returns:
            List[FileMerge]: The merges of the paths whose base differs from the raw render, sorted by path.
        """
        found: List[FileMerge] = []
        for path in sorted(raw):
            override = self._three_way(path)
            if override is None or not self._parsable(path, override.content):
                continue
            try:
                base = self.bases.read(path)
            except SEMergeBaseUnreadable:
                self.logger.warning("Skipped the merge of %s, whose base is unreadable.", path)
                continue
            if base is None:
                self.logger.debug("No base for %s yet.", path)
                continue
            if self._normalised(base) == self._normalised(raw[path]):
                self.logger.debug("The base of %s equals the new render.", path)
                continue
            found.append(self.merge.merge(path, base, override.content, raw[path]))
        self.logger.debug("Found %d merges.", len(found))
        return found

    def save_missing_bases(self, raw: Mapping[str, str]) -> List[str]:
        """Save the raw render as the base of each three-way override that has none.

        Args:
            raw (Mapping[str, str]): The raw render of the scope, by path.

        Returns:
            List[str]: The paths whose base was saved, sorted.
        """
        saved: List[str] = []
        for path in sorted(raw):
            if self._three_way(path) is None:
                continue
            try:
                known = self.bases.read(path)
            except SEMergeBaseUnreadable:
                self.logger.warning("Kept the unreadable base of %s.", path)
                continue
            if known is not None:
                continue
            self.bases.save(path, raw[path])
            saved.append(path)
            self.logger.info("Saved the base of %s.", path)
        return saved
