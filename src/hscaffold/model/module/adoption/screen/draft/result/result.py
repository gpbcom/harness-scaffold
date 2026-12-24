from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.screen.draft.enums import DraftOutcome
from hscaffold.model.module.adoption.screen.draft.finding.finding import DraftFinding
from hscaffold.model.module.adoption.screen.draft.result.exception import (
    SEDraftResultInvalidFindings,
    SEDraftResultInvalidInterface,
    SEDraftResultInvalidOutcome,
    SEDraftResultInvalidPage,
    SEDraftResultInvalidRoute,
    SEDraftResultInvalidWaitingItems,
)


class DraftResult(BaseModel):
    """What the drawing of one screen specification gave.

    Attributes:
        WAITING_ITEMS_MIN (int): The smallest number of statements waiting.
        interface (str): The name of the interface the screen belongs to.
        route (str): The route of the screen, starting with ``/``.
        outcome (DraftOutcome): What the drawing did.
        page (Optional[str]): The root-relative POSIX path of the page, when there is one.
        waiting_items (int): The number of statements still marked ``(Proposed)``.
        findings (List[DraftFinding]): The statements that cannot be accepted as they are.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    WAITING_ITEMS_MIN: ClassVar[int] = 0

    interface: str = Field(description="The name of the interface the screen belongs to.")
    route: str = Field(description="The route of the screen, starting with /.")
    outcome: DraftOutcome = Field(description="What the drawing did.")
    page: Optional[str] = Field(default=None, description="The root-relative POSIX path of the page.")
    waiting_items: int = Field(default=0, description="The number of statements still marked (Proposed).")
    findings: List[DraftFinding] = Field(default=[], description="The statements that cannot be accepted as they are.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("interface", mode="before")
    def validate_interface(cls, value: JsonValue) -> str:
        """Check that ``interface`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEDraftResultInvalidInterface: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDraftResultInvalidInterface(f"Invalid interface: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("route", mode="before")
    def validate_route(cls, value: JsonValue) -> str:
        """Check that ``route`` starts with ``/``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped route.

        Raises:
            SEDraftResultInvalidRoute: If the value is not a string starting with ``/``.
        """
        if not isinstance(value, str) or not value.strip().startswith("/"):
            raise SEDraftResultInvalidRoute(f"Invalid route: {value!r}.", "Must start with /.")
        return value.strip()

    @field_validator("outcome", mode="before")
    def validate_outcome(cls, value: JsonValue) -> DraftOutcome:
        """Check that ``outcome`` is a DraftOutcome or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            DraftOutcome: The outcome.

        Raises:
            SEDraftResultInvalidOutcome: If the value is not a DraftOutcome.
        """
        if isinstance(value, DraftOutcome):
            return value
        allowed = [member.value for member in DraftOutcome]
        if isinstance(value, str) and value.strip() in allowed:
            return DraftOutcome(value.strip())
        raise SEDraftResultInvalidOutcome(f"Invalid outcome: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("page", mode="before")
    def validate_page(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``page`` is a root-relative POSIX path.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped path, or ``None``.

        Raises:
            SEDraftResultInvalidPage: If the value is not a root-relative POSIX path.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=False):
            raise SEDraftResultInvalidPage(
                f"Invalid page: {value!r}.", "Must be a relative path with / separators, no drive and no .. segment."
            )
        return value.strip()

    @field_validator("waiting_items", mode="before")
    def validate_waiting_items(cls, value: JsonValue) -> int:
        """Check that ``waiting_items`` is at least ``WAITING_ITEMS_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number, ``WAITING_ITEMS_MIN`` for ``None``.

        Raises:
            SEDraftResultInvalidWaitingItems: If the value is not an integer of at least the minimum.
        """
        if value is None:
            return cls.WAITING_ITEMS_MIN
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.WAITING_ITEMS_MIN:
            raise SEDraftResultInvalidWaitingItems(
                f"Invalid waiting_items: {value!r}.", f"Must be an integer of at least {cls.WAITING_ITEMS_MIN}."
            )
        return value

    @field_validator("findings", mode="before")
    def validate_findings(cls, value: JsonValue) -> JsonValue:
        """Keep a list of draft findings, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEDraftResultInvalidFindings: If the value is not a list of draft findings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (DraftFinding, dict)) for item in value):
            raise SEDraftResultInvalidFindings("Invalid findings.", "Must be a list of draft findings.")
        return list(value)
