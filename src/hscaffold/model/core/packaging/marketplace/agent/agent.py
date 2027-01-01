from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.packaging.marketplace.agent.exception import SEAgentPluginManifestInvalidExtensions
from hscaffold.model.core.packaging.marketplace.agent.extension.exception import SEInvalidManifestExtensionException
from hscaffold.model.core.packaging.marketplace.agent.extension.extension import ManifestExtension
from hscaffold.model.core.packaging.marketplace.manifest.manifest import PluginManifest


class AgentPluginManifest(PluginManifest):
    """Root manifest of a plugin, on the agent-plugins.org schema.

    Attributes:
        KEBAB_CASE (ClassVar[re.Pattern[str]]): Pattern of a kebab-case word.
        OPENAI (ClassVar[str]): Namespace of the OpenAI extensions.
        ONBOARDING (ClassVar[str]): Key of the onboarding skill in the OpenAI extensions.
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        name (str): Name of the plugin.
        version (str): Version of the plugin.
        description (str): What the plugin does.
        homepage (str): Home page of the plugin.
        repository (str): Source repository of the plugin.
        license (str): Licence of the plugin.
        extensions (List[ManifestExtension]): Extensions of the manifest, dumped by namespace.
    """

    OPENAI: ClassVar[str] = "com.openai"
    ONBOARDING: ClassVar[str] = "onboardingSkill"

    extensions: List[ManifestExtension] = Field(
        default=[], description="Extensions of the agent-plugins.org manifest, by namespace."
    )

    @field_validator("extensions", mode="before")
    def validate_extensions(cls, value: Union[JsonValue, List[ManifestExtension]]) -> List[ManifestExtension]:
        """Read the extensions from a mapping of namespace to text settings or from a list of extensions.

        Args:
            value (Union[JsonValue, List[ManifestExtension]]): The raw extensions.

        Returns:
            List[ManifestExtension]: The extensions in their order, every text stripped, empty for ``None``.

        Raises:
            SEAgentPluginManifestInvalidExtensions: If the value is no mapping of mappings or list of extensions,
                holds a blank text, or names a namespace or a key twice once stripped.
        """
        if value is None:
            return []
        refusal = SEAgentPluginManifestInvalidExtensions(
            f"Invalid extensions: {value!r}.",
            "Must be a dictionary of namespaces, each holding non-blank text keys and values.",
        )
        items: List[Union[JsonValue, ManifestExtension]] = []
        if isinstance(value, dict) and all(isinstance(settings, dict) for settings in value.values()):
            items.extend({"namespace": name, "settings": settings} for name, settings in value.items())
        elif isinstance(value, list) and value:
            items.extend(value)
        else:
            raise refusal
        try:
            extensions = [ManifestExtension.model_validate(item) for item in items]
        except (SEInvalidManifestExtensionException, ValidationError) as error:
            raise refusal from error
        if len({extension.namespace for extension in extensions}) != len(extensions):
            raise refusal
        return extensions

    @field_serializer("extensions")
    def serialize_extensions(self, extensions: List[ManifestExtension]) -> Dict[str, Dict[str, str]]:
        """Write the extensions back as the mapping of namespace to settings.

        Args:
            extensions (List[ManifestExtension]): The extensions of the manifest.

        Returns:
            Dict[str, Dict[str, str]]: The settings of each namespace, in the lists' order.
        """
        return {
            extension.namespace: {entry.key: entry.value for entry in extension.settings} for extension in extensions
        }

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def onboarding_skill(self) -> Optional[str]:
        """Give the onboarding skill the OpenAI extension names.

        Returns:
            Optional[str]: The path of the skill, or ``None`` when the namespace or the key is absent.
        """
        return next(
            (
                entry.value
                for extension in self.extensions
                if extension.namespace == self.OPENAI
                for entry in extension.settings
                if entry.key == self.ONBOARDING
            ),
            None,
        )
