from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.spec.duplicate.enums import DuplicateKind, DuplicateReason, DuplicateStatus
from hscaffold.model.module.spec.duplicate.pair.exception import (
    SEDuplicatePairInvalidFirst,
    SEDuplicatePairInvalidFirstId,
    SEDuplicatePairInvalidKind,
    SEDuplicatePairInvalidReasons,
    SEDuplicatePairInvalidSecond,
    SEDuplicatePairInvalidSecondId,
    SEDuplicatePairInvalidShared,
    SEDuplicatePairInvalidStatus,
    SEDuplicatePairSamePage,
)


class DuplicatePair(BaseModel):
    """Two persona pages or two entity pages that may describe one thing.

    Attributes:
        ID_PATTERN (ClassVar[str]): The shape of the id of a page.
        PATH_SEPARATOR (ClassVar[str]): What separates the segments of a page's path.
        kind (DuplicateKind): Whether the two pages are personas or entities.
        first (str): The page a merge keeps, relative to the specifications folder.
        second (str): The page a merge merges away, relative to the specifications folder.
        first_id (str): The id of the first page.
        second_id (str): The id of the second page.
        reasons (List[DuplicateReason]): Why the two pages look like one thing.
        shared (List[str]): The field names or use case ids the two pages share.
        status (DuplicateStatus): The state of the pair.
    """

    ID_PATTERN: ClassVar[str] = r"^[A-Z]+(?:-[FT]\d+-)?\d+$"
    PATH_SEPARATOR: ClassVar[str] = "/"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        validate_default=True,
    )

    kind: DuplicateKind = Field(description="Whether the two pages are personas or entities.")
    first: str = Field(description="The page a merge keeps, relative to the specifications folder.")
    second: str = Field(description="The page a merge merges away, relative to the specifications folder.")
    first_id: str = Field(description="The id of the first page.")
    second_id: str = Field(description="The id of the second page.")
    reasons: List[DuplicateReason] = Field(description="Why the two pages look like one thing.")
    shared: List[str] = Field(default_factory=list, description="The field names or use case ids the pages share.")
    status: DuplicateStatus = Field(default=DuplicateStatus.POSSIBLE, description="The state of the pair.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> DuplicateKind:
        """Check that ``kind`` is a kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            DuplicateKind: The kind.

        Raises:
            SEDuplicatePairInvalidKind: If the value is no kind.
        """
        allowed = [kind.value for kind in DuplicateKind]
        if isinstance(value, str) and value.strip() in allowed:
            return DuplicateKind(value.strip())
        raise SEDuplicatePairInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("first", mode="before")
    def validate_first(cls, value: JsonValue) -> str:
        """Check that ``first`` is a relative POSIX path below the specifications folder and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEDuplicatePairInvalidFirst: If the value is no string, is empty, is absolute or leaves the folder.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or "\\" in text or text.startswith(cls.PATH_SEPARATOR) or ".." in text.split(cls.PATH_SEPARATOR):
            raise SEDuplicatePairInvalidFirst(
                f"Invalid first: {value!r}.", "Must be a relative path below the specifications folder."
            )
        return text

    @field_validator("second", mode="before")
    def validate_second(cls, value: JsonValue) -> str:
        """Check that ``second`` is a relative POSIX path below the specifications folder and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEDuplicatePairInvalidSecond: If the value is no string, is empty, is absolute or leaves the folder.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or "\\" in text or text.startswith(cls.PATH_SEPARATOR) or ".." in text.split(cls.PATH_SEPARATOR):
            raise SEDuplicatePairInvalidSecond(
                f"Invalid second: {value!r}.", "Must be a relative path below the specifications folder."
            )
        return text

    @field_validator("first_id", mode="before")
    def validate_first_id(cls, value: JsonValue) -> str:
        """Check that ``first_id`` is the id of a page and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEDuplicatePairInvalidFirstId: If the value is no string or does not match ``ID_PATTERN``.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.ID_PATTERN, text):
            raise SEDuplicatePairInvalidFirstId(f"Invalid first_id: {value!r}.", "Must be an id such as E-F4-06.")
        return text

    @field_validator("second_id", mode="before")
    def validate_second_id(cls, value: JsonValue) -> str:
        """Check that ``second_id`` is the id of a page and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEDuplicatePairInvalidSecondId: If the value is no string or does not match ``ID_PATTERN``.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.ID_PATTERN, text):
            raise SEDuplicatePairInvalidSecondId(f"Invalid second_id: {value!r}.", "Must be an id such as E-F4-06.")
        return text

    @field_validator("reasons", mode="before")
    def validate_reasons(cls, value: JsonValue) -> List[DuplicateReason]:
        """Check that ``reasons`` holds at least one reason, each once.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[DuplicateReason]: The reasons, in their order.

        Raises:
            SEDuplicatePairInvalidReasons: If the value is no list, is empty, repeats or holds an unknown reason.
        """
        allowed = [reason.value for reason in DuplicateReason]
        action = f"Must be a non-empty list, with no repeat, of {', '.join(allowed)}."
        items = value if isinstance(value, (list, tuple)) else []
        texts = [item.strip() for item in items if isinstance(item, str) and item.strip() in allowed]
        if not texts or len(texts) != len(items) or len(set(texts)) != len(texts):
            raise SEDuplicatePairInvalidReasons(f"Invalid reasons: {value!r}.", action)
        return [DuplicateReason(text) for text in texts]

    @field_validator("shared", mode="before")
    def validate_shared(cls, value: JsonValue) -> List[str]:
        """Check that ``shared`` is a list of non-empty one-line strings and strip them, ``None`` becoming empty.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped names.

        Raises:
            SEDuplicatePairInvalidShared: If the value is no list, or an item is no non-empty one-line string.
        """
        if value is None:
            return []
        action = "Must be a list of non-empty single lines."
        if not isinstance(value, (list, tuple)):
            raise SEDuplicatePairInvalidShared(f"Invalid shared: {value!r}.", action)
        texts = [item.strip() if isinstance(item, str) else "" for item in value]
        if any(not text or "\r" in text or "\n" in text for text in texts):
            raise SEDuplicatePairInvalidShared(f"Invalid shared: {value!r}.", action)
        return texts

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> DuplicateStatus:
        """Check that ``status`` is a status or its value, ``None`` becoming ``POSSIBLE``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            DuplicateStatus: The status.

        Raises:
            SEDuplicatePairInvalidStatus: If the value is no status.
        """
        if value is None:
            return DuplicateStatus.POSSIBLE
        allowed = [status.value for status in DuplicateStatus]
        if isinstance(value, str) and value.strip() in allowed:
            return DuplicateStatus(value.strip())
        raise SEDuplicatePairInvalidStatus(f"Invalid status: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @model_validator(mode="after")
    def validate_pages(self) -> DuplicatePair:  # noqa: N804
        """Check that the pair is made of two different pages with two different ids.

        Returns:
            DuplicatePair: This pair.

        Raises:
            SEDuplicatePairSamePage: If both sides are one page or one id.
        """
        if self.first == self.second or self.first_id == self.second_id:
            raise SEDuplicatePairSamePage(
                f"Invalid pair: {self.first_id} and {self.second_id} are one page or one id.",
                "Must be two different pages with two different ids.",
            )
        return self

    def with_status(self, status: DuplicateStatus) -> DuplicatePair:
        """Build a validated pair with another status.

        Args:
            status (DuplicateStatus): The new status.

        Returns:
            DuplicatePair: The new pair, the rest unchanged.
        """
        return DuplicatePair(
            kind=self.kind,
            first=self.first,
            second=self.second,
            first_id=self.first_id,
            second_id=self.second_id,
            reasons=self.reasons,
            shared=self.shared,
            status=status,
        )
