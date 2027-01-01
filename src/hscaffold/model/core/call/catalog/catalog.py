from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    field_serializer,
    field_validator,
    model_validator,
)

# First-party imports
from hscaffold.model.core.call.catalog.exception import (
    SERetryPolicyCatalogInvalidEntry,
    SERetryPolicyCatalogInvalidKey,
    SERetryPolicyCatalogInvalidPolicies,
    SERetryPolicyCatalogMissingDefault,
)
from hscaffold.model.core.call.entry.entry import RetryPolicyEntry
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
        policies (List[RetryPolicyEntry]): The policy of each key, in the order read.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    SECTION: ClassVar[str] = "call-retry"
    KEY_PATTERN: ClassVar[str] = r"(agent|http)\.[a-z0-9]+(-[a-z0-9]+)*"
    DEFAULT_NAME: ClassVar[str] = "default"
    DEFAULT_KEYS: ClassVar[Tuple[str, ...]] = ("agent.default", "http.default")

    policies: List[RetryPolicyEntry] = Field(description="The retry policy of each key.")

    @field_validator("policies", mode="before")
    def validate_policies(cls, value: JsonValue) -> List[RetryPolicyEntry]:
        """Check the keys and the entries of the section.

        Args:
            value (JsonValue): The raw mapping of keys to entries, or the list of the entries or of their mappings.

        Returns:
            List[RetryPolicyEntry]: The entries, in the order read.

        Raises:
            SERetryPolicyCatalogInvalidPolicies: If it holds no entry, is no mapping or list of entries, or gives a
                key twice.
            SERetryPolicyCatalogInvalidKey: If a key does not match ``KEY_PATTERN``.
            SERetryPolicyCatalogInvalidEntry: If an entry is not a valid retry policy.
        """
        refusal = (
            f"Invalid {cls.SECTION}: {value!r}.",
            "Must be a mapping of keys to retry policies, with at least one entry.",
        )
        if not isinstance(value, (dict, list)) or not value:
            raise SERetryPolicyCatalogInvalidPolicies(*refusal)
        pairs: List[Tuple[JsonValue, JsonValue]] = []
        if isinstance(value, dict):
            pairs = list(value.items())
        else:
            for item in value:
                if isinstance(item, RetryPolicyEntry):
                    pairs.append((item.key, item.policy))
                elif isinstance(item, dict) and set(item) == {"key", "policy"}:
                    pairs.append((item["key"], item["policy"]))
                else:
                    raise SERetryPolicyCatalogInvalidPolicies(*refusal)
        policies: Dict[str, RetryPolicy] = {}
        for key, entry in pairs:
            if not isinstance(key, str) or not fullmatch(cls.KEY_PATTERN, key):
                raise SERetryPolicyCatalogInvalidKey(
                    f"Invalid key: {cls.SECTION}.{key}.",
                    "Must be agent.<name> or http.<name>, the name in kebab-case.",
                )
            if key in policies:
                raise SERetryPolicyCatalogInvalidPolicies(
                    f"Invalid {cls.SECTION}: {key} is given twice.",
                    "Must hold each key once.",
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
        return [RetryPolicyEntry(key=key, policy=policy) for key, policy in policies.items()]

    @field_serializer("policies")
    def serialize_policies(self, policies: List[RetryPolicyEntry]) -> Dict[str, RetryPolicy]:
        """Write the entries back as the mapping of the section.

        Args:
            policies (List[RetryPolicyEntry]): The entries.

        Returns:
            Dict[str, RetryPolicy]: The policy of each key, in the order of the entries.
        """
        return {entry.key: entry.policy for entry in policies}

    @model_validator(mode="after")
    def validate_defaults(self) -> RetryPolicyCatalog:  # noqa: N804
        """Check that each family has its default entry.

        Returns:
            RetryPolicyCatalog: The catalogue itself.

        Raises:
            SERetryPolicyCatalogMissingDefault: If a key of ``DEFAULT_KEYS`` is absent.
        """
        for key in self.DEFAULT_KEYS:
            if key not in self.keys():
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
        policies = {entry.key: entry.policy for entry in self.policies}
        return policies.get(key, policies[f"{family}.{self.DEFAULT_NAME}"])

    def keys(self) -> List[str]:
        """Return the keys of the entries.

        Returns:
            List[str]: The keys, in the order of the entries.
        """
        return [entry.key for entry in self.policies]
