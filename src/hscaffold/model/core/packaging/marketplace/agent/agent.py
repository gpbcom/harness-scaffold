from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.marketplace.agent.exception import SEAgentPluginManifestInvalidExtensions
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
        extensions (Dict[str, Dict[str, str]]): Extensions of the manifest, by namespace.
    """

    OPENAI: ClassVar[str] = "com.openai"
    ONBOARDING: ClassVar[str] = "onboardingSkill"

    extensions: Dict[str, Dict[str, str]] = Field(
        default_factory=dict, description="Extensions of the agent-plugins.org manifest, by namespace."
    )

    @field_validator("extensions", mode="before")
    def validate_extensions(cls, value: JsonValue) -> Dict[str, Dict[str, str]]:
        """Check that the extensions map each namespace to text settings.

        Args:
            value (JsonValue): The raw extensions.

        Returns:
            Dict[str, Dict[str, str]]: The extensions, every key and value stripped, empty for ``None``.

        Raises:
            SEAgentPluginManifestInvalidExtensions: If the value is not a dictionary of dictionaries of non-blank
                strings, or two of its keys are the same once stripped.
        """
        if value is None:
            return {}
        message = f"Invalid extensions: {value!r}."
        action = "Must be a dictionary of namespaces, each holding non-blank text keys and values."
        if not isinstance(value, dict):
            raise SEAgentPluginManifestInvalidExtensions(message, action)
        extensions: Dict[str, Dict[str, str]] = {}
        for namespace, settings in value.items():
            name = namespace.strip() if isinstance(namespace, str) else ""
            if not name or name in extensions or not isinstance(settings, dict):
                raise SEAgentPluginManifestInvalidExtensions(message, action)
            extensions[name] = {}
            for key, setting in settings.items():
                label = key.strip() if isinstance(key, str) else ""
                text = setting.strip() if isinstance(setting, str) else ""
                if not label or not text or label in extensions[name]:
                    raise SEAgentPluginManifestInvalidExtensions(message, action)
                extensions[name][label] = text
        return extensions

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def onboarding_skill(self) -> Optional[str]:
        """Give the onboarding skill the OpenAI extension names.

        Returns:
            Optional[str]: The path of the skill, or ``None`` when the namespace or the key is absent.
        """
        return self.extensions.get(self.OPENAI, {}).get(self.ONBOARDING)
