from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.packaging.marketplace.agent.agent import AgentPluginManifest
from hscaffold.model.core.packaging.marketplace.agent.exception import (
    SEAgentPluginManifestInvalidExtensions,
    SEInvalidAgentPluginManifestException,
)
from hscaffold.model.core.packaging.marketplace.manifest.exception import (
    SEInvalidPluginManifestException,
    SEPluginManifestInvalidDescription,
    SEPluginManifestInvalidHomepage,
    SEPluginManifestInvalidLicense,
    SEPluginManifestInvalidName,
    SEPluginManifestInvalidRepository,
    SEPluginManifestInvalidVersion,
)


class TestAgentPluginManifest:
    SKILL: str = "skills/hscaffold-setup/SKILL.md"
    INHERITED: Dict[str, str] = {
        "name": "hscaffold",
        "version": "1.2.3",
        "description": "Installs the engine.",
        "homepage": "https://github.com/gpbcom/harness-scaffold",
        "repository": "https://github.com/gpbcom/harness-scaffold",
        "license": "Apache-2.0",
    }
    DATA: Dict[str, JsonValue] = {**INHERITED, "extensions": {"com.openai": {"onboardingSkill": SKILL}}}
    EXCEPTIONS: Dict[str, Type[SEInvalidPluginManifestException]] = {
        "name": SEPluginManifestInvalidName,
        "version": SEPluginManifestInvalidVersion,
        "description": SEPluginManifestInvalidDescription,
        "homepage": SEPluginManifestInvalidHomepage,
        "repository": SEPluginManifestInvalidRepository,
        "license": SEPluginManifestInvalidLicense,
    }

    def test_defaults(self) -> None:
        manifest = AgentPluginManifest.model_validate(self.INHERITED)

        assert manifest.extensions == {}
        with pytest.raises(ValidationError):
            AgentPluginManifest.model_validate({})

    def test_full_valid_construction(self) -> None:
        padded: Dict[str, JsonValue] = {field: f"  {value}\n" for field, value in self.INHERITED.items()}
        padded["extensions"] = {" com.openai ": {" onboardingSkill\n": f"  {self.SKILL}\n"}}

        manifest = AgentPluginManifest.model_validate(padded)

        assert manifest.model_dump() == self.DATA

    def test_none_becomes_the_default(self) -> None:
        manifest = AgentPluginManifest.model_validate({**self.DATA, "extensions": None})

        assert manifest.extensions == {}

    @pytest.mark.parametrize("field", ["name", "version", "description", "homepage", "repository", "license"])
    @pytest.mark.parametrize("value", [None, "", "   ", 1, True, ["hscaffold"]])
    def test_an_inherited_field_is_refused_as_in_a_plugin_manifest(self, field: str, value: JsonValue) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            AgentPluginManifest.model_validate({**self.DATA, field: value})

    @pytest.mark.parametrize(
        "value",
        [
            [],
            "com.openai",
            True,
            1,
            {"": {}},
            {"   ": {}},
            {"com.openai": "onboardingSkill"},
            {"com.openai": ["onboardingSkill"]},
            {"com.openai": None},
            {"com.openai": {"": "skills"}},
            {"com.openai": {"   ": "skills"}},
            {"com.openai": {"onboardingSkill": ""}},
            {"com.openai": {"onboardingSkill": "   "}},
            {"com.openai": {"onboardingSkill": None}},
            {"com.openai": {"onboardingSkill": 1}},
            {"com.openai": {"onboardingSkill": True}},
            {"com.openai": {"onboardingSkill": {"path": "skills"}}},
        ],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEAgentPluginManifestInvalidExtensions):
            AgentPluginManifest.model_validate({**self.DATA, "extensions": value})

    def test_an_extensions_error_is_an_agent_plugin_manifest_error(self) -> None:
        assert issubclass(SEAgentPluginManifestInvalidExtensions, SEInvalidAgentPluginManifestException)
        assert issubclass(SEInvalidAgentPluginManifestException, SEInvalidPluginManifestException)

    def test_the_onboarding_skill_is_the_one_of_the_openai_extension(self) -> None:
        manifest = AgentPluginManifest.model_validate(self.DATA)

        assert manifest.onboarding_skill == self.SKILL

    @pytest.mark.parametrize(
        "extensions",
        [
            {},
            {"com.anthropic": {"onboardingSkill": "skills/other/SKILL.md"}},
            {"com.openai": {}},
            {"com.openai": {"displayName": "Harness-Scaffold"}},
        ],
    )
    def test_there_is_no_onboarding_skill_when_it_is_absent(self, extensions: JsonValue) -> None:
        manifest = AgentPluginManifest.model_validate({**self.DATA, "extensions": extensions})

        assert manifest.onboarding_skill is None

    def test_the_dump_is_the_json_form_of_the_root_manifest(self) -> None:
        dumped = AgentPluginManifest.model_validate(self.DATA).model_dump()

        assert dumped == self.DATA

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            AgentPluginManifest.model_validate({**self.DATA, "colour": "red"})

    def test_round_trip(self) -> None:
        manifest = AgentPluginManifest.model_validate(self.DATA)

        dumped = json.loads(json.dumps(manifest.model_dump()))

        assert dumped == self.DATA
        assert AgentPluginManifest.model_validate(dumped) == manifest

    def test_a_manifest_cannot_be_changed(self) -> None:
        manifest = AgentPluginManifest.model_validate(self.DATA)

        with pytest.raises(ValidationError):
            manifest.extensions = {}
