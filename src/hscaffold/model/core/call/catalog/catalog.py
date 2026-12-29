from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, Dict, Tuple

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.model.core.call.catalog.exception import (
    SERetryPolicyCatalogInvalidEntry,
    SERetryPolicyCatalogInvalidKey,
    SERetryPolicyCatalogInvalidPolicies,
    SERetryPolicyCatalogMissingDefault,
)
from hscaffold.model.core.call.policy.exception import SEInvalidRetryPolicyException
from hscaffold.model.core.call.policy.policy import RetryPolicy


class RetryPolicyCatalog(BaseModel):
    """The retry policies of the whole ``call-retry`` section.

    Attributes:
        model_config (ConfigDict): Unknown keys refused and frozen.
        SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the policies.
        KEY_PATTERN (ClassVar[str]): The pattern of a key, a family then a name.
        DEFAULT_NAME (ClassVar[str]): The name of the default entry of a family.
        DEFAULT_KEYS (ClassVar[Tuple[str, ...]]): The default entries every catalogue holds.
        policies (Dict[str, RetryPolicy]): The policy of each key.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    SECTION: ClassVar[str] = "call-retry"
    KEY_PATTERN: ClassVar[str] = r"(agent|http)\.[a-z0-9]+(-[a-z0-9]+)*"
    DEFAULT_NAME: ClassVar[str] = "default"
    DEFAULT_KEYS: ClassVar[Tuple[str, ...]] = ("agent.default", "http.default")

    policies: Dict[str, RetryPolicy] = Field(description="The retry policy of each key.")

    @field_validator("policies", mode="before")
    def validate_policies(cls, value: JsonValue) -> Dict[str, RetryPolicy]:
        """Check the keys and the entries of the section.

        Args:
            value (JsonValue): The raw mapping of keys to entries.

        Returns:
            Dict[str, RetryPolicy]: The policy of each key.

        Raises:
            SERetryPolicyCatalogInvalidPolicies: If it is not a mapping that holds an entry.
            SERetryPolicyCatalogInvalidKey: If a key does not match ``KEY_PATTERN``.
            SERetryPolicyCatalogInvalidEntry: If an entry is not a valid retry policy.
        """
        if not isinstance(value, dict) or not value:
            raise SERetryPolicyCatalogInvalidPolicies(
                f"Invalid {cls.SECTION}: {value!r}.",
                "Must be a mapping of keys to retry policies, with at least one entry.",
            )
        policies: Dict[str, RetryPolicy] = {}
        for key, entry in value.items():
            if not isinstance(key, str) or not fullmatch(cls.KEY_PATTERN, key):
                raise SERetryPolicyCatalogInvalidKey(
                    f"Invalid key: {cls.SECTION}.{key}.",
                    "Must be agent.<name> or http.<name>, the name in kebab-case.",
                )
            try:
                policies[key] = RetryPolicy.model_validate(entry)
            except SEInvalidRetryPolicyException as error:
                raise SERetryPolicyCatalogInvalidEntry(
                    f"Invalid {cls.SECTION}.{key}. "  # noqa: E501
                    f"{error.cause}",
                    error.action,
                ) from error
            except ValidationError as error:
                raise SERetryPolicyCatalogInvalidEntry(
                    f"Invalid {cls.SECTION}.{key}.",
                    "Must be a mapping with only the keys attempts, wait-s, factor, wait-s-max and retried.",
                ) from error
        return policies

    @model_validator(mode="after")
    def validate_defaults(self) -> RetryPolicyCatalog:  # noqa: N804
        """Check that each family has its default entry.

        Returns:
            RetryPolicyCatalog: The catalogue itself.

        Raises:
            SERetryPolicyCatalogMissingDefault: If a key of ``DEFAULT_KEYS`` is absent.
        """
        for key in self.DEFAULT_KEYS:
            if key not in self.policies:
                raise SERetryPolicyCatalogMissingDefault(
                    f"Missing entry: {self.SECTION}.{key}.",
                    "Add the default entry of the family.",
                )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def policy(self, key: str) -> RetryPolicy:
        """Return the policy of a key, or the default one of its family.

        Args:
            key (str): The key, such as ``agent.reviewer`` or ``http.github``.

        Returns:
            RetryPolicy: The entry of the key, else the entry ``<family>.default``.

        Raises:
            SERetryPolicyCatalogInvalidKey: If the key does not match ``KEY_PATTERN``.
        """
        if not fullmatch(self.KEY_PATTERN, key):
            raise SERetryPolicyCatalogInvalidKey(
                f"Invalid key: {self.SECTION}.{key}.",
                "Must be agent.<name> or http.<name>, the name in kebab-case.",
            )
        family = key.split(".", 1)[0]
        return self.policies.get(key, self.policies[f"{family}.{self.DEFAULT_NAME}"])
