from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.notify.ledger.exception import (
    SENotifyLedgerInvalidIds,
    SENotifyLedgerInvalidRetry,
    SENotifyLedgerOverlap,
)
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification


class NotifyLedger(BaseModel):
    """The notifications already dealt with, the content of ``.git/hscaffold/notify/sent.json``.

    Attributes:
        sent (List[str]): The ids sent.
        dropped (List[str]): The ids dropped after their second failure.
        retry (List[Notification]): The notifications that failed once, to be tried once more.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    sent: List[str] = Field(default_factory=list, description="The ids sent.")
    dropped: List[str] = Field(default_factory=list, description="The ids dropped after their second failure.")
    retry: List[Notification] = Field(default_factory=list, description="The notifications to be tried once more.")

    @field_validator("sent", "dropped", mode="before")
    def validate_ids(cls, value: Optional[JsonValue]) -> List[str]:
        """Check that the ids are a list of strings with the shape of a notification's id.

        Args:
            value (Optional[JsonValue]): The raw ids.

        Returns:
            List[str]: The stripped ids, empty when ``None``.

        Raises:
            SENotifyLedgerInvalidIds: If the value is not such a list.
        """
        if value is None:
            return []
        items = value if isinstance(value, list) else [value]
        ids = [
            item.strip() for item in items if isinstance(item, str) and fullmatch(Notification.ID_PATTERN, item.strip())
        ]
        if not isinstance(value, list) or len(ids) != len(items):
            raise SENotifyLedgerInvalidIds(
                f"Invalid ids: {value!r}.",
                "Must be a list of notification ids.",
            )
        return ids

    @field_validator("retry", mode="before")
    def validate_retry(cls, value: Optional[Union[JsonValue, List[Notification]]]) -> List[Notification]:
        """Check that the retries are a list of notifications, or of dictionaries that make them.

        Args:
            value (Optional[Union[JsonValue, List[Notification]]]): The raw retries.

        Returns:
            List[Notification]: The notifications, empty when ``None``.

        Raises:
            SENotifyLedgerInvalidRetry: If the value is not such a list.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, (Notification, dict)) for item in value):
            raise SENotifyLedgerInvalidRetry(
                f"Invalid retry: {value!r}.",
                "Must be a list of notifications.",
            )
        try:
            return [Notification.model_validate(item) for item in value]
        except (ValidationError, SEInvalidModelException) as error:
            raise SENotifyLedgerInvalidRetry(
                f"Invalid retry: {value!r}.",
                "Must make valid notifications.",
            ) from error

    @model_validator(mode="after")
    def validate_overlap(self) -> NotifyLedger:  # noqa: N804
        """Check that no id is in two of ``sent``, ``dropped`` and ``retry``.

        Returns:
            NotifyLedger: The ledger.

        Raises:
            SENotifyLedgerOverlap: If an id is in two of them.
        """
        retried = {notification.id for notification in self.retry}
        overlap = (set(self.sent) & set(self.dropped)) | (retried & {*self.sent, *self.dropped})
        if overlap:
            raise SENotifyLedgerOverlap(
                f"Invalid ledger: the ids {sorted(overlap)!r} are in two lists.",
                "Must hold each id in one of sent, dropped and retry.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def knows(self, notification_id: str) -> bool:
        """Say whether an id is already in the ledger.

        Args:
            notification_id (str): The id of a notification.

        Returns:
            bool: Whether the id is in ``sent``, ``dropped`` or ``retry``.
        """
        return notification_id in {*self.sent, *self.dropped, *(item.id for item in self.retry)}
