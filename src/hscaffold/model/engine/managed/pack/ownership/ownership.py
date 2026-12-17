from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.pack.ownership.exception import (
    SEPackOwnershipInvalidFolders,
    SEPackOwnershipInvalidPack,
)


class PackOwnership(BaseModel):
    """The folders one language pack owns in a generation.

    Attributes:
        ROOT (ClassVar[str]): The folder that stands for the whole root.
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        pack (str): The name of the language pack.
        folders (List[str]): The folders the pack owns, relative to the root, with forward slashes.
    """

    ROOT: ClassVar[str] = "."
    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    pack: str = Field(description="The name of the language pack.")
    folders: List[str] = Field(
        default_factory=lambda: ["."],
        description="The folders the pack owns, relative to the root, with forward slashes.",
    )

    ############################
    # Internal Helpers Methods #
    ############################

    def _clean_folder(self, value: JsonValue) -> Optional[str]:
        """Strip a folder and refuse any that is not ``.`` or a relative path inside the root.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The cleaned folder, or ``None`` when it is no string, is empty, holds a backslash, is
                absolute, starts with a drive letter, or has an empty, ``.`` or ``..`` segment.
        """
        if not isinstance(value, str):
            return None
        text = value.strip()
        if text.endswith(self.PATH_SEPARATOR):
            text = text[: -len(self.PATH_SEPARATOR)]
        if not text:
            return None
        if text == self.ROOT:
            return text
        if "\\" in text or text.startswith(self.PATH_SEPARATOR) or re.match(self.DRIVE_PATTERN, text):
            return None
        if any(segment in ("", ".", "..") for segment in text.split(self.PATH_SEPARATOR)):
            return None
        return text

    def _folders_overlap(self, first: str, second: str) -> bool:
        """Tell whether two folders are equal, or one is inside the other, case-folded.

        Args:
            first (str): The first folder.
            second (str): The second folder.

        Returns:
            bool: ``True`` when they overlap.
        """
        left = first.casefold()
        right = second.casefold()
        if self.ROOT in (left, right):
            return True
        return (
            left == right
            or left.startswith(right + self.PATH_SEPARATOR)
            or right.startswith(left + self.PATH_SEPARATOR)
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("pack", mode="before")
    def validate_pack(cls, value: JsonValue) -> str:
        """Check that ``pack`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped pack name.

        Raises:
            SEPackOwnershipInvalidPack: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPackOwnershipInvalidPack(f"Invalid pack: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("folders", mode="before")
    def validate_folders(cls, value: JsonValue) -> List[str]:
        """Check the folders, clean each one and keep their order.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The cleaned folders, or ``["."]`` for ``None``.

        Raises:
            SEPackOwnershipInvalidFolders: If the value is not a non-empty list of distinct relative folders, or
                holds ``.`` beside another folder.
        """
        if value is None:
            return [cls.ROOT]
        cleaned: List[str] = []
        if isinstance(value, list):
            cleaned = [cls._clean_folder(cls, item) or "" for item in value]  # type: ignore[call-arg,arg-type]
        folded = [folder.casefold() for folder in cleaned]
        if (
            not isinstance(value, list)
            or not cleaned
            or "" in cleaned
            or len(set(folded)) != len(folded)
            or (cls.ROOT in cleaned and len(cleaned) > 1)
        ):
            raise SEPackOwnershipInvalidFolders(
                f"Invalid folders: {value!r}.",
                "Must be a non-empty list of distinct relative folders with forward slashes, or only '.'.",
            )
        return cleaned

    def owns(self, path: str) -> bool:
        """Tell whether the pack owns a path.

        Args:
            path (str): The path, relative to the root, with forward slashes.

        Returns:
            bool: ``True`` when the pack owns the whole root, or the path is a folder or inside one.
        """
        if self.folders == [self.ROOT]:
            return True
        folded = path.casefold()
        return any(
            folded == folder.casefold() or folded.startswith(folder.casefold() + self.PATH_SEPARATOR)
            for folder in self.folders
        )

    def overlaps(self, other: PackOwnership) -> Optional[str]:
        """Find the first folder that overlaps a folder of another ownership.

        Args:
            other (PackOwnership): The other ownership.

        Returns:
            Optional[str]: The first folder of this ownership that overlaps, or ``None`` when they share nothing.
        """
        for folder in self.folders:
            if any(self._folders_overlap(folder, theirs) for theirs in other.folders):
                return folder
        return None
