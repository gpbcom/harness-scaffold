from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.branch.enums import BranchAction
from hscaffold.model.module.board.branch.report.exception import (
    SEBranchReportInvalidBase,
    SEBranchReportInvalidBaseReference,
    SEBranchReportInvalidNotes,
    SEBranchReportInvalidRemote,
    SEBranchReportInvalidVerdicts,
)
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict


class BranchReport(BaseModel):
    """The report of the verdicts of every branch, judged against one base branch (E-F6-02).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        REQUIRED (ClassVar[List[str]]): The fields that have no default.
        base (str): The name of the branch judged against, such as ``develop``.
        base_reference (str): The full reference of the base, such as ``refs/remotes/origin/develop``.
        remote (Optional[str]): The remote whose branches were read, ``None`` when none were.
        notes (List[str]): The sentences to print before the table.
        verdicts (List[BranchVerdict]): The verdicts, in order.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    REQUIRED: ClassVar[List[str]] = ["base", "base_reference"]

    base: str = Field(description="The name of the branch judged against, such as develop.")
    base_reference: str = Field(description="The full reference of the base, such as refs/remotes/origin/develop.")
    remote: Optional[str] = Field(default=None, description="The remote whose branches were read, None when none were.")
    notes: List[str] = Field(default_factory=list, description="The sentences to print before the table.")
    verdicts: List[BranchVerdict] = Field(default_factory=list, description="The verdicts, in order.")

    @model_validator(mode="before")
    def validate_required(cls, data: JsonValue) -> JsonValue:
        """Give a missing required field the value ``None``, so that its own validator refuses it.

        Args:
            data (JsonValue): The raw input.

        Returns:
            JsonValue: The input, with each missing required field set to ``None``.
        """
        if not isinstance(data, dict):
            return data
        return {**{name: None for name in cls.REQUIRED}, **data}

    @field_validator("base", mode="before")
    def validate_base(cls, value: JsonValue) -> str:
        """Check that ``base`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEBranchReportInvalidBase: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBranchReportInvalidBase(f"Invalid base: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("base_reference", mode="before")
    def validate_base_reference(cls, value: JsonValue) -> str:
        """Check that ``base_reference`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEBranchReportInvalidBaseReference: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBranchReportInvalidBaseReference(
                f"Invalid base_reference: {value!r}.", "Must be a non-empty string."
            )
        return text

    @field_validator("remote", mode="before")
    def validate_remote(cls, value: JsonValue) -> Optional[str]:
        """Check that ``remote`` is a non-empty string and strip it, ``None`` giving ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEBranchReportInvalidRemote: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBranchReportInvalidRemote(f"Invalid remote: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("notes", mode="before")
    def validate_notes(cls, value: JsonValue) -> List[str]:
        """Check that ``notes`` is a list of non-empty strings and strip them, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped notes.

        Raises:
            SEBranchReportInvalidNotes: If the value is no list or an item is no non-empty string.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEBranchReportInvalidNotes(f"Invalid notes: {value!r}.", "Must be a list of sentences.")
        notes: List[str] = []
        for item in value:
            text = item.strip() if isinstance(item, str) else ""
            if not text:
                raise SEBranchReportInvalidNotes(f"Invalid note: {item!r}.", "Must be a non-empty string.")
            notes.append(text)
        return notes

    @field_validator("verdicts", mode="before")
    def validate_verdicts(cls, value: JsonValue) -> List[BranchVerdict]:
        """Check that ``verdicts`` is a list of branch verdicts, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[BranchVerdict]: The verdicts.

        Raises:
            SEBranchReportInvalidVerdicts: If the value is no list or an item is no verdict.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEBranchReportInvalidVerdicts(f"Invalid verdicts: {value!r}.", "Must be a list of branch verdicts.")
        verdicts: List[BranchVerdict] = []
        for item in value:
            try:
                verdicts.append(BranchVerdict.model_validate(item))
            except (SEInvalidModelException, ValidationError) as error:
                raise SEBranchReportInvalidVerdicts(
                    f"Invalid verdict: {item!r}.", "Must be a branch verdict."
                ) from error
        return verdicts

    ############################
    # Publicly Exposed Methods #
    ############################

    def doomed(self) -> List[BranchVerdict]:
        """Return the verdicts whose action is delete.

        Returns:
            List[BranchVerdict]: The verdicts to delete, in order.
        """
        return [verdict for verdict in self.verdicts if verdict.action == BranchAction.DELETE]

    def live(self) -> List[BranchVerdict]:
        """Return the verdicts whose action is rebase.

        Returns:
            List[BranchVerdict]: The verdicts to rebase, in order.
        """
        return [verdict for verdict in self.verdicts if verdict.action == BranchAction.REBASE]
