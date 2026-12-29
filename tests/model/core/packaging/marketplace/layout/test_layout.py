from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.packaging.marketplace.layout.exception import (
    SEInvalidToolLayoutException,
    SEToolLayoutInvalidCatalogue,
    SEToolLayoutInvalidManifest,
    SEToolLayoutInvalidMcp,
    SEToolLayoutInvalidOnboarding,
    SEToolLayoutInvalidSkills,
    SEToolLayoutInvalidValidator,
)
from hscaffold.model.core.packaging.marketplace.layout.layout import ToolLayout


class TestToolLayout:
    DATA: Dict[str, str] = {
        "catalogue": ".claude-plugin/marketplace.json",
        "manifest": ".claude-plugin/plugin.json",
        "mcp": ".mcp.json",
        "onboarding": "skills/hscaffold-setup/SKILL.md",
        "skills": "skills",
        "validator": "claude plugin validate",
    }
    EXCEPTIONS: Dict[str, Type[SEInvalidToolLayoutException]] = {
        "catalogue": SEToolLayoutInvalidCatalogue,
        "manifest": SEToolLayoutInvalidManifest,
        "mcp": SEToolLayoutInvalidMcp,
        "onboarding": SEToolLayoutInvalidOnboarding,
        "skills": SEToolLayoutInvalidSkills,
        "validator": SEToolLayoutInvalidValidator,
    }

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in ToolLayout.model_fields.values())
        with pytest.raises(ValidationError):
            ToolLayout.model_validate({})

    def test_full_valid_construction(self) -> None:
        layout = ToolLayout.model_validate({field: f"  {value}\n" for field, value in self.DATA.items()})

        assert layout.catalogue == ".claude-plugin/marketplace.json"
        assert layout.manifest == ".claude-plugin/plugin.json"
        assert layout.mcp == ".mcp.json"
        assert layout.onboarding == "skills/hscaffold-setup/SKILL.md"
        assert layout.skills == "skills"
        assert layout.validator == "claude plugin validate"

    @pytest.mark.parametrize("field", ["catalogue", "onboarding", "validator"])
    def test_an_empty_catalogue_onboarding_and_validator_are_accepted(self, field: str) -> None:
        layout = ToolLayout.model_validate({**self.DATA, field: ""})

        assert layout.model_dump()[field] == ""

    @pytest.mark.parametrize("field", ["catalogue", "manifest", "mcp", "onboarding", "skills", "validator"])
    def test_none_becomes_the_default(self, field: str) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            ToolLayout.model_validate({**self.DATA, field: None})

    @pytest.mark.parametrize("field", ["catalogue", "manifest", "mcp", "onboarding", "skills", "validator"])
    @pytest.mark.parametrize("value", [1, True, ["skills"], {"path": "skills"}])
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            ToolLayout.model_validate({**self.DATA, field: value})

    @pytest.mark.parametrize("field", ["manifest", "mcp", "skills"])
    @pytest.mark.parametrize("value", ["", "   "])
    def test_a_blank_manifest_mcp_or_skills_path_is_refused(self, field: str, value: str) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            ToolLayout.model_validate({**self.DATA, field: value})

    @pytest.mark.parametrize("field", ["catalogue", "manifest", "mcp", "onboarding", "skills"])
    @pytest.mark.parametrize("value", ["/etc/plugin.json", "..", "../plugin.json", "skills/../..", "a/../b"])
    def test_a_path_leaving_the_plugin_is_refused(self, field: str, value: str) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            ToolLayout.model_validate({**self.DATA, field: value})

    @pytest.mark.parametrize(
        "value",
        ["claude | tee log", "claude; rm x", "claude && rm x", "claude > log", "claude < input"],
    )
    def test_a_validator_with_a_shell_operator_is_refused(self, value: str) -> None:
        with pytest.raises(SEToolLayoutInvalidValidator):
            ToolLayout.model_validate({**self.DATA, "validator": value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            ToolLayout.model_validate({**self.DATA, "colour": "red"})

    def test_round_trip(self) -> None:
        layout = ToolLayout.model_validate(self.DATA)

        dumped = json.loads(json.dumps(layout.model_dump()))

        assert dumped == self.DATA
        assert ToolLayout.model_validate(dumped) == layout

    def test_a_layout_cannot_be_changed(self) -> None:
        layout = ToolLayout.model_validate(self.DATA)

        with pytest.raises(ValidationError):
            layout.skills = "other"
