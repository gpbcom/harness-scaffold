from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Union

# Third-party imports
from pydantic import (
    Field,
    JsonValue,
    SerializerFunctionWrapHandler,
    ValidationError,
    field_validator,
    model_serializer,
)

# First-party imports
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.group.exception import SEInvalidCountGroupException
from hscaffold.model.core.entry.group.group import CountGroup
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.verdict.count.kind.exception import SEFindingCountsInvalidCounts


class FindingCounts(QaModel):
    """The findings by kind then by rating, where a model would otherwise hold a dictionary (D66).

    Attributes:
        bug (Optional[List[CountEntry]]): The bugs by severity, if counted.
        usability_issue (Optional[List[CountEntry]]): The usability issues by impact, if counted.
        ambiguity (Optional[List[CountEntry]]): The ambiguities, if counted.
        test_defect (Optional[List[CountEntry]]): The test defects, if counted.
        not_yet_delivered (Optional[List[CountEntry]]): The findings on features not delivered yet, if counted.
    """

    bug: Optional[List[CountEntry]] = Field(default=None, description="The bugs by severity.")
    usability_issue: Optional[List[CountEntry]] = Field(default=None, description="The usability issues by impact.")
    ambiguity: Optional[List[CountEntry]] = Field(default=None, description="The ambiguities.")
    test_defect: Optional[List[CountEntry]] = Field(default=None, description="The test defects.")
    not_yet_delivered: Optional[List[CountEntry]] = Field(
        default=None, description="The findings on features not delivered yet."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("bug", "usability_issue", "ambiguity", "test_defect", "not_yet_delivered", mode="before")
    def validate_kind_counts(cls, value: Union[JsonValue, List[CountEntry]]) -> Optional[List[CountEntry]]:
        """Read the counts of one kind from a mapping of rating to count or from a list, and keep ``None``.

        Args:
            value (Union[JsonValue, List[CountEntry]]): The raw input.

        Returns:
            Optional[List[CountEntry]]: The counts, in their order, or ``None``.

        Raises:
            SEFindingCountsInvalidCounts: If the value is no mapping or list, holds an invalid count or names a
                rating twice.
        """
        if value is None:
            return None
        try:
            return CountGroup.model_validate({"key": "counts", "counts": value}).counts
        except (SEInvalidCountGroupException, ValidationError) as error:
            raise SEFindingCountsInvalidCounts(
                f"Invalid counts: {value!r}.", "Must map each rating once to a whole number of at least 0."
            ) from error

    @model_serializer(mode="wrap")
    def serialize_counts(self, handler: SerializerFunctionWrapHandler) -> Dict[str, Dict[str, int]]:
        """Write each kind that is set as its mapping of rating to count.

        Args:
            handler (Callable): The default serialiser of the model.

        Returns:
            Dict[str, Dict[str, int]]: The counts of each kind that is set, keyed by the value of the kind.
        """
        members: Dict[str, Optional[List[JsonValue]]] = handler(self)
        return {
            name.replace("_", "-"): {entry.key: entry.count for entry in map(CountEntry.model_validate, entries)}
            for name, entries in members.items()
            if entries is not None
        }

    def counts_for(self, kind: FindingKind) -> List[CountEntry]:
        """Give the counts of one finding kind.

        Args:
            kind (FindingKind): The kind.

        Returns:
            List[CountEntry]: The counts by rating, empty when the kind is absent.
        """
        match kind:
            case FindingKind.BUG:
                entries = self.bug
            case FindingKind.USABILITY_ISSUE:
                entries = self.usability_issue
            case FindingKind.AMBIGUITY:
                entries = self.ambiguity
            case FindingKind.TEST_DEFECT:
                entries = self.test_defect
            case FindingKind.NOT_YET_DELIVERED:
                entries = self.not_yet_delivered
        return entries if entries is not None else []
