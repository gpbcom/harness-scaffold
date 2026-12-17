from __future__ import annotations

# Standard library imports
from typing import ClassVar, Tuple

# Third-party imports
from pydantic import BaseModel, ConfigDict, JsonValue, model_validator

# First-party imports
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigInvalidSection,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
)


class HarnessSection(BaseModel):
    """Base of every model of harness.yaml, which refuses credentials, unknown keys and missing keys.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys of the file in kebab-case (D38) while the fields keep their snake_case names.
        SECTION (ClassVar[str]): The dotted path of the model in the file, empty at the root.
        CREDENTIAL_WORDS (ClassVar[Tuple[str, ...]]): The words that make a key a credential.
        KEYRING_SUFFIX (ClassVar[str]): The suffix of a key that names a keyring entry.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    SECTION: ClassVar[str] = ""
    CREDENTIAL_WORDS: ClassVar[Tuple[str, ...]] = ("credential", "key", "passphrase", "password", "secret", "token")
    KEYRING_SUFFIX: ClassVar[str] = "-key"

    @model_validator(mode="before")
    def validate_keys(cls, value: JsonValue) -> JsonValue:
        """Check the keys of a section before its fields are validated.

        Args:
            value (JsonValue): The raw section, or an instance of the model.

        Returns:
            JsonValue: The value, unchanged.

        Raises:
            SEHarnessConfigInvalidSection: If the value is not a mapping.
            SEHarnessConfigCredential: If a key looks like a credential.
            SEHarnessConfigUnknownKey: If a key is not a field of the model.
            SEHarnessConfigMissingKey: If a required field is absent.
        """
        if isinstance(cls, type) and isinstance(value, cls):
            return value
        aliases = {name: str(field.alias) for name, field in cls.model_fields.items()}
        allowed = ", ".join(aliases.values())
        if not isinstance(value, dict):
            raise SEHarnessConfigInvalidSection(
                f"Invalid {cls.SECTION or 'harness.yaml'}: a {type(value).__name__} where a mapping is expected.",
                f"Use a mapping with the keys {allowed}.",
            )
        for key in value:
            if cls.is_credential(str(key)):
                path = f"{cls.SECTION}.{key}" if cls.SECTION else f"{key}"
                raise SEHarnessConfigCredential(
                    f"Invalid {path}: harness.yaml never holds a credential.",
                    f"Keep the credential in the keyring and name its entry in a key ending {cls.KEYRING_SUFFIX!r}.",
                )
        for key in value:
            if key not in aliases.values():
                path = f"{cls.SECTION}.{key}" if cls.SECTION else f"{key}"
                raise SEHarnessConfigUnknownKey(
                    f"Unknown key {path}.",
                    f"Use one of the keys {allowed}.",
                )
        for name, field in cls.model_fields.items():
            alias = aliases[name]
            if field.is_required() and alias not in value:
                path = f"{cls.SECTION}.{alias}" if cls.SECTION else alias
                raise SEHarnessConfigMissingKey(
                    f"Missing key {path}.",
                    f"Add {alias} to the section.",
                )
        return value

    ############################
    # Publicly Exposed Methods #
    ############################

    @staticmethod
    def is_credential(key: str) -> bool:
        """Tell whether a key names a credential rather than a keyring entry.

        Args:
            key (str): The key of harness.yaml.

        Returns:
            bool: ``False`` for a key ending in ``-key``, else whether one of its words is a credential word.
        """
        if key.endswith(HarnessSection.KEYRING_SUFFIX):
            return False
        return any(part in HarnessSection.CREDENTIAL_WORDS for part in key.lower().split("-"))
