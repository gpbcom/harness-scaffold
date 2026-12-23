from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.verdict.check.check import VerdictCheck
from hscaffold.model.module.ticket.verdict.page.exception import (
    SEVerdictPageCountMismatch,
    SEVerdictPageInvalidChecks,
    SEVerdictPageInvalidOffset,
    SEVerdictPageInvalidSize,
    SEVerdictPageInvalidTotal,
)


class VerdictPage(BaseModel):
    """One page of the verdict, whole checks only (REQ-T06-12).

    Attributes:
        SIZE_ITEMS_MIN (int): The smallest page size, in checks.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        offset (int): The index of the first check of the page.
        size_items (int): The most checks the page holds.
        total (int): The number of checks of the verdict.
        checks (List[VerdictCheck]): The checks of the page.
    """

    SIZE_ITEMS_MIN: ClassVar[int] = 1

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    offset: int = Field(description="The index of the first check of the page.")
    size_items: int = Field(description="The most checks the page holds.")
    total: int = Field(description="The number of checks of the verdict.")
    checks: List[VerdictCheck] = Field(default=[], description="The checks of the page.")

    @field_validator("offset", mode="before")
    def validate_offset(cls, value: Optional[JsonValue]) -> int:
        """Check that ``offset`` is an integer of 0 or more, never a boolean.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            int: The value.

        Raises:
            SEVerdictPageInvalidOffset: If the value is no such integer.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SEVerdictPageInvalidOffset(f"Invalid offset: {value!r}.", "Must be an integer of 0 or more.")
        return value

    @field_validator("size_items", mode="before")
    def validate_size_items(cls, value: Optional[JsonValue]) -> int:
        """Check that ``size_items`` is an integer of ``SIZE_ITEMS_MIN`` or more, never a boolean.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            int: The value.

        Raises:
            SEVerdictPageInvalidSize: If the value is no such integer.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.SIZE_ITEMS_MIN:
            raise SEVerdictPageInvalidSize(
                f"Invalid size_items: {value!r}.", f"Must be an integer of {cls.SIZE_ITEMS_MIN} or more."
            )
        return value

    @field_validator("total", mode="before")
    def validate_total(cls, value: Optional[JsonValue]) -> int:
        """Check that ``total`` is an integer of 0 or more, never a boolean.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            int: The value.

        Raises:
            SEVerdictPageInvalidTotal: If the value is no such integer.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SEVerdictPageInvalidTotal(f"Invalid total: {value!r}.", "Must be an integer of 0 or more.")
        return value

    @field_validator("checks", mode="before")
    def validate_checks(cls, value: Optional[JsonValue]) -> List[VerdictCheck]:
        """Check that ``checks`` is a list of checks, and turn ``None`` into ``[]``.

        Args:
            value (Optional[JsonValue]): The raw input, each item a ``VerdictCheck`` or a dictionary that is one.

        Returns:
            List[VerdictCheck]: The checks.

        Raises:
            SEVerdictPageInvalidChecks: If the value is no list of checks.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEVerdictPageInvalidChecks(f"Invalid checks: {value!r}.", "Must be a list of checks.")
        checks: List[VerdictCheck] = []
        for position, item in enumerate(value, start=1):
            if isinstance(item, VerdictCheck):
                checks.append(item)
                continue
            if not isinstance(item, dict):
                raise SEVerdictPageInvalidChecks(
                    f"Invalid checks: item {position} is {item!r}.",
                    "Each check must be a dictionary of the check's keys.",
                )
            try:
                checks.append(VerdictCheck.model_validate(item))
            except ValidationError as error:
                raise SEVerdictPageInvalidChecks(
                    f"Invalid checks: item {position} is refused.",
                    "Fix that check's fields.",
                ) from error
            except SEInvalidModelException as error:
                raise SEVerdictPageInvalidChecks(
                    f"Invalid checks: item {position} is refused. {error.cause}",
                    "Fix that check's field.",
                ) from error
        return checks

    @model_validator(mode="after")
    def validate_counts(self) -> VerdictPage:  # noqa: N804
        """Check that the page holds no more checks than its size and does not reach past the total.

        Returns:
            VerdictPage: The model, unchanged.

        Raises:
            SEVerdictPageCountMismatch: If the checks do not fit the size or the total.
        """
        if len(self.checks) > self.size_items:
            raise SEVerdictPageCountMismatch(
                f"Invalid checks: {len(self.checks)} for size_items {self.size_items}.",
                "A page holds at most size_items checks.",
            )
        if self.offset + len(self.checks) > self.total:
            raise SEVerdictPageCountMismatch(
                f"Invalid checks: offset {self.offset} and {len(self.checks)} checks reach past total {self.total}.",
                "A page ends at the total at most.",
            )
        return self

    @property
    def next_offset(self) -> Optional[int]:
        """Give the offset of the next page.

        Returns:
            Optional[int]: The offset after the checks while some remain and the page is not empty, else ``None``.
        """
        following = self.offset + len(self.checks)
        if self.checks and following < self.total:
            return following
        return None
