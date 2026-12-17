from __future__ import annotations

# Standard library imports
from difflib import SequenceMatcher
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.engine.managed.override.merge.exception import SEMergeChoicesInvalid
from hscaffold.model.engine.managed.merge.enums import MergeHunkKind, OverlapChoice
from hscaffold.model.engine.managed.merge.hunk.hunk import MergeHunk
from hscaffold.model.engine.managed.merge.merge import FileMerge


class ThreeWayMerge:
    """The pure line-based merge of the engine's previous render, the team's override and the engine's new render.

    Attributes:
        BOM (ClassVar[str]): The byte order mark stripped from a text.
        logger (Logger): The logger of the merge.

    Notes:
        - **It never reads or writes a file.**
        - **No content is logged**, only paths and counts.
    """

    BOM: ClassVar[str] = "﻿"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the merge.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _normalise(self, text: str) -> str:
        """Normalise the line ends to newlines and strip a leading byte order mark.

        Args:
            text (str): The raw text.

        Returns:
            str: The normalised text.
        """
        return text.replace("\r\n", "\n").replace("\r", "\n").removeprefix(self.BOM)

    def _lines(self, text: str) -> List[str]:
        """Split a text into lines that keep their newline.

        Args:
            text (str): The normalised text.

        Returns:
            List[str]: The lines, the last one without a line end when the text has none.
        """
        parts = text.split("\n")
        self.logger.debug("Split a text into %d parts.", len(parts))
        lines = [part + "\n" for part in parts[:-1]]
        if parts[-1]:
            lines.append(parts[-1])
        return lines

    def _changes(self, base: List[str], side: List[str]) -> List[Tuple[int, int, int, int]]:
        """List the regions where a side differs from the base.

        Args:
            base (List[str]): The base lines.
            side (List[str]): The lines of one side.

        Returns:
            List[Tuple[int, int, int, int]]: The base range and the side range of each region.
        """
        matcher = SequenceMatcher(None, base, side, autojunk=False)
        found = [(i1, i2, j1, j2) for tag, i1, i2, j1, j2 in matcher.get_opcodes() if tag != "equal"]
        self.logger.debug("Found %d changed regions.", len(found))
        return found

    def _apply(
        self,
        base: List[str],
        side: List[str],
        changes: List[Tuple[int, int, int, int]],
        low: int,
        high: int,
    ) -> List[str]:
        """Build the lines of a side over a base range.

        Args:
            base (List[str]): The base lines.
            side (List[str]): The lines of the side.
            changes (List[Tuple[int, int, int, int]]): The changes of the side inside the range.
            low (int): The first base line of the range, 0-based.
            high (int): One past the last base line of the range.

        Returns:
            List[str]: The side's lines over the range.
        """
        lines: List[str] = []
        position = low
        for start, end, side_start, side_end in changes:
            lines.extend(base[position:start])
            lines.extend(side[side_start:side_end])
            position = end
        lines.extend(base[position:high])
        self.logger.debug("Built %d lines over the base range %d to %d.", len(lines), low, high)
        return lines

    def _hunk(
        self,
        base: List[str],
        team: List[str],
        engine: List[str],
        team_changes: List[Tuple[int, int, int, int]],
        engine_changes: List[Tuple[int, int, int, int]],
    ) -> MergeHunk:
        """Build the hunk of one group of touching changes.

        Args:
            base (List[str]): The base lines.
            team (List[str]): The team's lines.
            engine (List[str]): The engine's lines.
            team_changes (List[Tuple[int, int, int, int]]): The team's changes of the group.
            engine_changes (List[Tuple[int, int, int, int]]): The engine's changes of the group.

        Returns:
            MergeHunk: The merged hunk, or the overlap when both sides changed differently.
        """
        every = team_changes + engine_changes
        low = min(change[0] for change in every)
        high = max(change[1] for change in every)
        team_lines = self._apply(base, team, team_changes, low, high)
        engine_lines = self._apply(base, engine, engine_changes, low, high)
        self.logger.debug("Building the hunk of base lines %d to %d.", low, high)
        overlap = bool(team_changes) and bool(engine_changes) and team_lines != engine_lines
        return MergeHunk(
            kind=MergeHunkKind.OVERLAP if overlap else MergeHunkKind.MERGED,
            start_line=low + 1,
            base_lines=base[low:high],
            team_lines=team_lines,
            engine_lines=engine_lines,
        )

    def _group(
        self,
        base: List[str],
        team: List[str],
        engine: List[str],
        team_changes: List[Tuple[int, int, int, int]],
        engine_changes: List[Tuple[int, int, int, int]],
    ) -> List[MergeHunk]:
        """Group the changes of both sides that overlap or touch, and build a hunk for each group.

        Args:
            base (List[str]): The base lines.
            team (List[str]): The team's lines.
            engine (List[str]): The engine's lines.
            team_changes (List[Tuple[int, int, int, int]]): The team's changes.
            engine_changes (List[Tuple[int, int, int, int]]): The engine's changes.

        Returns:
            List[MergeHunk]: The hunks, sorted by start line.
        """
        tagged = [(change, True) for change in team_changes] + [(change, False) for change in engine_changes]
        tagged.sort(key=self._order)
        hunks: List[MergeHunk] = []
        group_team: List[Tuple[int, int, int, int]] = []
        group_engine: List[Tuple[int, int, int, int]] = []
        high = -1
        for change, is_team in tagged:
            if (group_team or group_engine) and change[0] > high:
                hunks.append(self._hunk(base, team, engine, group_team, group_engine))
                group_team, group_engine = [], []
            (group_team if is_team else group_engine).append(change)
            high = max(high, change[1])
        if group_team or group_engine:
            hunks.append(self._hunk(base, team, engine, group_team, group_engine))
        self.logger.debug("Grouped the changes into %d hunks.", len(hunks))
        return hunks

    def _order(self, item: Tuple[Tuple[int, int, int, int], bool]) -> Tuple[int, int, bool]:
        """Return the sort key of a tagged change.

        Args:
            item (Tuple[Tuple[int, int, int, int], bool]): The change and whether it is the team's.

        Returns:
            Tuple[int, int, bool]: The start, the end and the side.
        """
        return (item[0][0], item[0][1], item[1])

    ############################
    # Publicly Exposed Methods #
    ############################

    def merge(self, path: str, base: str, team: str, engine: str) -> FileMerge:
        """Merge the team's override and the engine's new render over the engine's previous render.

        Args:
            path (str): The managed file's path.
            base (str): The engine's previous render.
            team (str): The team's override, merged into the previous render.
            engine (str): The engine's new render.

        Returns:
            FileMerge: The three texts, normalised, and the hunks where a side differs from the base.
        """
        base_text = self._normalise(base)
        team_text = self._normalise(team)
        engine_text = self._normalise(engine)
        base_lines = self._lines(base_text)
        team_lines = self._lines(team_text)
        engine_lines = self._lines(engine_text)
        hunks = self._group(
            base_lines,
            team_lines,
            engine_lines,
            self._changes(base_lines, team_lines),
            self._changes(base_lines, engine_lines),
        )
        overlaps = sum(1 for hunk in hunks if hunk.kind == MergeHunkKind.OVERLAP)
        self.logger.info("Merged %s: %d hunks, %d overlaps.", path, len(hunks), overlaps)
        return FileMerge(path=path, base_text=base_text, team_text=team_text, engine_text=engine_text, hunks=hunks)

    def resolve(self, merge: FileMerge, choices: Sequence[OverlapChoice] = ()) -> str:
        """Rebuild the text from the base, the merged hunks and the choice made for each overlap.

        Args:
            merge (FileMerge): The merge to resolve.
            choices (Sequence[OverlapChoice]): The choice of each overlap in order, the team's when missing.

        Returns:
            str: The resolved text.

        Raises:
            SEMergeChoicesInvalid: If there are more choices than overlaps.
        """
        overlaps = len(merge.overlaps)
        if len(choices) > overlaps:
            self.logger.error("Got %d choices for %d overlaps in %s.", len(choices), overlaps, merge.path)
            raise SEMergeChoicesInvalid(
                f"The merge of {merge.path} has {overlaps} overlaps but {len(choices)} choices.",
                "Give at most one choice per overlap.",
            )
        if not merge.hunks:
            return merge.team_text
        base = self._lines(merge.base_text)
        lines: List[str] = []
        position = 0
        overlap_number = 0
        for hunk in merge.hunks:
            lines.extend(base[position : hunk.start_line - 1])
            position = hunk.start_line - 1 + len(hunk.base_lines)
            if hunk.kind == MergeHunkKind.MERGED:
                lines.extend(hunk.kept_lines)
                continue
            engine = overlap_number < len(choices) and choices[overlap_number] == OverlapChoice.ENGINE
            lines.extend(hunk.engine_lines if engine else hunk.team_lines)
            overlap_number += 1
        lines.extend(base[position:])
        self.logger.debug("Resolved %s into %d lines.", merge.path, len(lines))
        return "".join(lines)

    def unmerged(self, merge: FileMerge) -> List[MergeHunk]:
        """List the engine's changes that a declined merge loses.

        Args:
            merge (FileMerge): The merge.

        Returns:
            List[MergeHunk]: The hunks the engine changed.
        """
        found = merge.engine_changes
        self.logger.debug("Found %d engine changes in %s.", len(found), merge.path)
        return found
