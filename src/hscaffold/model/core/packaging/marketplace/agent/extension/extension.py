from __future__ import annotations

# Standard library imports
from typing import List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.core.entry.text.exception import SEInvalidTextEntryException
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.core.packaging.marketplace.agent.extension.exception import (
    SEManifestExtensionInvalidNamespace,
    SEManifestExtensionInvalidSettings,
)


class ManifestExtension(BaseModel):
    """The settings one namespace adds to an agent-plugins.org manifest.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        namespace (str): Namespace of the settings, never blank.
        settings (List[TextEntry]): The text settings, each key once.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    namespace: str = Field(description="Namespace of the settings.")
    settings: List[TextEntry] = Field(description="The text settings of the namespace, each key once.")

    @field_validator("namespace", mode="before")
    def validate_namespace(cls, value: JsonValue) -> str:
        """Check that the namespace is a non-blank string.

        Args:
            value (JsonValue): The raw namespace.

        Returns:
            str: The namespace, stripped.

        Raises:
            SEManifestExtensionInvalidNamespace: If the value is not a non-blank string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEManifestExtensionInvalidNamespace(
            f"Invalid namespace: {value!r}.",  # noqa: E501
            "Must be a non-blank string.",
        )

    @field_validator("settings", mode="before")
    def validate_settings(cls, value: Union[JsonValue, List[TextEntry]]) -> List[TextEntry]:
        """Read the settings from a mapping of key to text or from a list of entries.

        Args:
            value (Union[JsonValue, List[TextEntry]]): The raw settings.

        Returns:
            List[TextEntry]: The settings in their order, every key and value stripped.

        Raises:
            SEManifestExtensionInvalidSettings: If the value is no mapping or list, holds a blank key or value, or
                names a key twice.
        """
        refusal = SEManifestExtensionInvalidSettings(
            f"Invalid settings: {value!r}.",  # noqa: E501
            "Must hold non-blank text keys and values, each key once.",
        )
        items: List[Union[JsonValue, TextEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "value": text} for key, text in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            entries = [TextEntry.model_validate(item) for item in items]
        except (SEInvalidTextEntryException, ValidationError) as error:
            raise refusal from error
        if not all(entry.key.strip() and entry.value.strip() for entry in entries):
            raise refusal
        settings = [TextEntry(key=entry.key.strip(), value=entry.value.strip()) for entry in entries]
        if len({entry.key for entry in settings}) != len(settings):
            raise refusal
        return settings
