from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.call.entry.exception import (
    SERetryPolicyEntryInvalidKey,
    SERetryPolicyEntryInvalidPolicy,
)
from hscaffold.model.core.call.policy.policy import RetryPolicy


class RetryPolicyEntry(BaseModel):
    """The retry policy of one key of the ``call-retry`` section.

    Attributes:
        model_config (ConfigDict): Unknown keys refused and frozen.
        key (str): The key of the entry, such as ``agent.default``.
        policy (RetryPolicy): The retry policy of the key.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str = Field(description="The key of the entry, such as agent.default.")
    policy: RetryPolicy = Field(description="The retry policy of the key.")

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> str:
        """Check the key of the entry.

        Args:
            value (JsonValue): The raw key.

        Returns:
            str: The stripped key.

        Raises:
            SERetryPolicyEntryInvalidKey: If it is not a string, or is empty once stripped.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SERetryPolicyEntryInvalidKey(f"Invalid key: {value!r}.", "Must be a non-empty string.")

    @field_validator("policy", mode="before")
    def validate_policy(cls, value: JsonValue) -> RetryPolicy:
        """Check the retry policy of the entry.

        Args:
            value (JsonValue): A ``RetryPolicy``, or the raw mapping of one.

        Returns:
            RetryPolicy: The policy.

        Raises:
            SERetryPolicyEntryInvalidPolicy: If it is neither a policy nor a mapping.
            SEInvalidRetryPolicyException: If the mapping is not a valid retry policy.
        """
        if isinstance(value, RetryPolicy):
            return value
        if isinstance(value, dict):
            return RetryPolicy.model_validate(value)
        raise SERetryPolicyEntryInvalidPolicy(f"Invalid policy: {value!r}.", "Must be a mapping of a retry policy.")
