from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator

# First-party imports
from hscaffold.model.module.board.watch.catalog.enums import WatchReason
from hscaffold.model.module.board.watch.catalog.reason.exception import SEWatchReasonTextsInvalidText


class WatchReasonTexts(BaseModel):
    """The sentence of each reason of the board watch (UC-F6-08, BR-F6-08).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads aliases and field names.
        choice (str): The sentence of ``choice``.
        classifier_failed (str): The sentence of ``classifier-failed``.
        diff_unreadable (str): The sentence of ``diff-unreadable``.
        disagreement (str): The sentence of ``disagreement``.
        draft (str): The sentence of ``draft``.
        not_allowed (str): The sentence of ``not-allowed``.
        not_on_the_diff (str): The sentence of ``not-on-the-diff``.
        not_the_persons_ticket (str): The sentence of ``not-the-persons-ticket``.
        no_change (str): The sentence of ``no-change``.
        no_ticket (str): The sentence of ``no-ticket``.
        one_change (str): The sentence of ``one-change``.
        own_answer (str): The sentence of ``own-answer``.
        pending (str): The sentence of ``pending``.
        protected_file (str): The sentence of ``protected-file``.
        question (str): The sentence of ``question``.
        reserved_action (str): The sentence of ``reserved-action``.
        several_changes (str): The sentence of ``several-changes``.
        too_many_comments (str): The sentence of ``too-many-comments``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    choice: str = Field(alias="choice", description="The sentence of choice.")
    classifier_failed: str = Field(alias="classifier-failed", description="The sentence of classifier-failed.")
    diff_unreadable: str = Field(alias="diff-unreadable", description="The sentence of diff-unreadable.")
    disagreement: str = Field(alias="disagreement", description="The sentence of disagreement.")
    draft: str = Field(alias="draft", description="The sentence of draft.")
    not_allowed: str = Field(alias="not-allowed", description="The sentence of not-allowed.")
    not_on_the_diff: str = Field(alias="not-on-the-diff", description="The sentence of not-on-the-diff.")
    not_the_persons_ticket: str = Field(
        alias="not-the-persons-ticket", description="The sentence of not-the-persons-ticket."
    )
    no_change: str = Field(alias="no-change", description="The sentence of no-change.")
    no_ticket: str = Field(alias="no-ticket", description="The sentence of no-ticket.")
    one_change: str = Field(alias="one-change", description="The sentence of one-change.")
    own_answer: str = Field(alias="own-answer", description="The sentence of own-answer.")
    pending: str = Field(alias="pending", description="The sentence of pending.")
    protected_file: str = Field(alias="protected-file", description="The sentence of protected-file.")
    question: str = Field(alias="question", description="The sentence of question.")
    reserved_action: str = Field(alias="reserved-action", description="The sentence of reserved-action.")
    several_changes: str = Field(alias="several-changes", description="The sentence of several-changes.")
    too_many_comments: str = Field(alias="too-many-comments", description="The sentence of too-many-comments.")

    @field_validator(
        "choice",
        "classifier_failed",
        "diff_unreadable",
        "disagreement",
        "draft",
        "not_allowed",
        "not_on_the_diff",
        "not_the_persons_ticket",
        "no_change",
        "no_ticket",
        "one_change",
        "own_answer",
        "pending",
        "protected_file",
        "question",
        "reserved_action",
        "several_changes",
        "too_many_comments",
        mode="before",
    )
    def validate_texts(cls, value: JsonValue, info: ValidationInfo) -> str:
        """Check that a sentence is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): Names the field being checked.

        Returns:
            str: The stripped sentence.

        Raises:
            SEWatchReasonTextsInvalidText: If the value is refused.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEWatchReasonTextsInvalidText(f"Invalid {info.field_name}: {value!r}.", "Must be a non-empty string.")
        return text

    ############################
    # Publicly Exposed Methods #
    ############################

    def __len__(self) -> int:
        """Count the reasons that have a sentence.

        Returns:
            int: The number of reasons.
        """
        return len(WatchReason)

    def text(self, reason: WatchReason) -> str:
        """Give the sentence of one reason.

        Args:
            reason (WatchReason): The reason.

        Returns:
            str: Its sentence.
        """
        return str(getattr(self, reason.name.lower()))
