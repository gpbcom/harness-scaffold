from __future__ import annotations

# Standard library imports
from typing import Callable, Dict, List, Optional

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    field_validator,
    model_serializer,
    model_validator,
)

# First-party imports
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.model.module.spec.clarification.edit.exception import SEInvalidClarificationEditException
from hscaffold.model.module.spec.clarification.option.exception import (
    SEClarificationOptionFreeWithEdit,
    SEClarificationOptionInvalidEdit,
    SEClarificationOptionInvalidFree,
    SEClarificationOptionInvalidLabel,
    SEClarificationOptionInvalidMoreEdits,
    SEClarificationOptionInvalidReason,
    SEClarificationOptionMoreWithoutEdit,
)


class ClarificationOption(BaseModel):
    """One answer proposed for a clarification question.

    Attributes:
        label (str): What the option says, on one line.
        reason (Optional[str]): Why it is proposed, on one line.
        edit (Optional[ClarificationEdit]): The edit it would make, or ``None`` when it leaves the text as it is.
        free (bool): Whether the person writes the new text of the line.
        more_edits (List[ClarificationEdit]): The edits written together with ``edit`` in the same approval.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        validate_default=True,
    )

    label: str = Field(description="What the option says, on one line.")
    reason: Optional[str] = Field(default=None, description="Why the option is proposed, on one line.")
    edit: Optional[ClarificationEdit] = Field(default=None, description="The edit the option would make, if any.")
    free: bool = Field(default=False, description="Whether the person writes the new text of the line.")
    more_edits: List[ClarificationEdit] = Field(
        default_factory=list, description="The edits written together with the edit, on other lines or pages."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("label", mode="before")
    def validate_label(cls, value: JsonValue) -> str:
        """Check that ``label`` is a non-empty one-line string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped label.

        Raises:
            SEClarificationOptionInvalidLabel: If the value is no string, is empty or holds a line break.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or "\r" in text or "\n" in text:
            raise SEClarificationOptionInvalidLabel(f"Invalid label: {value!r}.", "Must be a non-empty single line.")
        return text

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> Optional[str]:
        """Check that ``reason`` is absent or a non-empty one-line string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped reason, or ``None``.

        Raises:
            SEClarificationOptionInvalidReason: If the value is no string, is empty or holds a line break.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text or "\r" in text or "\n" in text:
            raise SEClarificationOptionInvalidReason(f"Invalid reason: {value!r}.", "Must be a non-empty single line.")
        return text

    @field_validator("edit", mode="before")
    def validate_edit(cls, value: JsonValue) -> Optional[ClarificationEdit]:
        """Check that ``edit`` is absent, a ``ClarificationEdit`` or a mapping of one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[ClarificationEdit]: The edit, or ``None``.

        Raises:
            SEClarificationOptionInvalidEdit: If the value is neither an edit nor a mapping.
        """
        if value is None or isinstance(value, ClarificationEdit):
            return value
        if isinstance(value, dict):
            return ClarificationEdit.model_validate(value)
        raise SEClarificationOptionInvalidEdit(
            f"Invalid edit: {value!r}.", "Must be a clarification edit or a mapping of one."
        )

    @field_validator("free", mode="before")
    def validate_free(cls, value: JsonValue) -> bool:
        """Check that ``free`` is a bool, ``None`` becoming ``False``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEClarificationOptionInvalidFree: If the value is neither ``None`` nor a bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEClarificationOptionInvalidFree(f"Invalid free: {value!r}.", "Must be true or false.")
        return value

    @field_validator("more_edits", mode="before")
    def validate_more_edits(cls, value: JsonValue) -> List[ClarificationEdit]:
        """Check that ``more_edits`` is a list of edits or of mappings of them, ``None`` becoming an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[ClarificationEdit]: The edits, in their order.

        Raises:
            SEClarificationOptionInvalidMoreEdits: If the value is no list, or an item is no valid edit.
        """
        if value is None:
            return []
        action = "Must be a list of clarification edits or of mappings of them."
        if not isinstance(value, list) or not all(isinstance(item, (ClarificationEdit, dict)) for item in value):
            raise SEClarificationOptionInvalidMoreEdits(f"Invalid more_edits: {value!r}.", action)
        try:
            return [ClarificationEdit.model_validate(item) for item in value]
        except (SEInvalidClarificationEditException, ValidationError) as error:
            raise SEClarificationOptionInvalidMoreEdits(f"Invalid more_edits: {value!r}.", action) from error

    @model_validator(mode="after")
    def validate_free_without_edit(self) -> ClarificationOption:  # noqa: N804
        """Check that a free option carries no edit, and that more edits come with an edit.

        Returns:
            ClarificationOption: The option.

        Raises:
            SEClarificationOptionFreeWithEdit: If ``free`` is set with an ``edit`` or with ``more_edits``.
            SEClarificationOptionMoreWithoutEdit: If ``more_edits`` is not empty and there is no ``edit``.
        """
        if self.free and (self.edit is not None or self.more_edits):
            raise SEClarificationOptionFreeWithEdit(
                "Invalid option: free with an edit.", "Must not carry an edit when the person writes the text."
            )
        if self.more_edits and self.edit is None:
            raise SEClarificationOptionMoreWithoutEdit(
                "Invalid option: more_edits with no edit.", "Must carry an edit when it carries more edits."
            )
        return self

    @model_serializer(mode="wrap")
    def serialize_without_empty_more_edits(
        self, handler: Callable[[ClarificationOption], Dict[str, JsonValue]]
    ) -> Dict[str, JsonValue]:
        """Leave the further edits out of a dump when there are none.

        Args:
            handler (Callable[[ClarificationOption], Dict[str, JsonValue]]): Pydantic's own dump step.

        Returns:
            Dict[str, JsonValue]: The dump, with no ``more-edits`` key when the list is empty.
        """
        data: Dict[str, JsonValue] = handler(self)
        if not self.more_edits:
            data.pop("more-edits", None)
            data.pop("more_edits", None)
        return data
