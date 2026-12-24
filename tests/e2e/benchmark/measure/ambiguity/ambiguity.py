from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue


class AmbiguityCount:
    """The ambiguities seeded in a sample that a contender's outputs name.

    Attributes:
        KINDS (ClassVar[Tuple[str, ...]]): The kinds of seeded item.
        items (Dict[str, Tuple[str, str]]): The kind and the casefolded marker of each seeded item, by id.
    """

    KINDS: ClassVar[Tuple[str, ...]] = (
        "vague-word",
        "placeholder",
        "contradictions",
        "terminology-drift",
        "corpus-meaning",
    )

    def __init__(self, seeded: Path) -> None:
        """Read the seeded items.

        Args:
            seeded (Path): The YAML list of ``{id, kind, marker}``.

        Raises:
            ValueError: If the file is not such a list, a kind is unknown, an id repeats or a marker is empty.
        """
        rows: JsonValue = yaml.safe_load(seeded.read_text(encoding="utf-8"))
        if not isinstance(rows, list):
            raise ValueError(f"Invalid seeded file: {seeded}. Must be a list of items.")
        self.items: Dict[str, Tuple[str, str]] = {}
        for row in rows:
            self._add(row)

    ############################
    # Internal Helpers Methods #
    ############################

    def _add(self, row: JsonValue) -> None:
        """Check one seeded item and keep it.

        Args:
            row (JsonValue): The raw item.

        Raises:
            ValueError: If the item lacks a key, its kind is unknown, its id repeats or its marker is empty.
        """
        if not isinstance(row, dict) or not {"id", "kind", "marker"} <= row.keys():
            raise ValueError(f"Invalid seeded item: {row!r}. Must have an id, a kind and a marker.")
        identifier, kind, marker = str(row["id"]), str(row["kind"]), row["marker"]
        if kind not in self.KINDS:
            raise ValueError(f"Invalid kind of {identifier}: {kind!r}. Must be one of {', '.join(self.KINDS)}.")
        if identifier in self.items:
            raise ValueError(f"Repeated seeded id: {identifier!r}. Must be unique.")
        if not isinstance(marker, str) or not marker.strip():
            raise ValueError(f"Invalid marker of {identifier}: {marker!r}. Must be a text that is not empty.")
        self.items[identifier] = (kind, marker.casefold())

    ############################
    # Publicly Exposed Methods #
    ############################

    def found(self, text: str) -> List[str]:
        """Give the seeded items whose marker appears in a text, whatever its case.

        Args:
            text (str): The outputs of the contender's steps.

        Returns:
            List[str]: Their ids, sorted.
        """
        folded = text.casefold()
        return sorted(identifier for identifier, (_, marker) in self.items.items() if marker in folded)

    def by_kind(self, text: str) -> Dict[str, int]:
        """Count the items found in a text, kind by kind.

        Args:
            text (str): The outputs of the contender's steps.

        Returns:
            Dict[str, int]: Every kind of ``KINDS`` with its number found, 0 included.
        """
        kinds = [self.items[identifier][0] for identifier in self.found(text)]
        return {kind: kinds.count(kind) for kind in self.KINDS}
