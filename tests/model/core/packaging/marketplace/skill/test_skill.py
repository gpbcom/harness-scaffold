from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.packaging.marketplace.skill.exception import (
    SEInvalidPluginSkillException,
    SEPluginSkillInvalidName,
    SEPluginSkillInvalidText,
)
from hscaffold.model.core.packaging.marketplace.skill.skill import PluginSkill


class TestPluginSkill:
    DATA: Dict[str, str] = {
        "name": "hscaffold-install",
        "text": "---\nname: hscaffold-install\ndescription: Install it.\n---\n\nBody.\n",
    }
    EXCEPTIONS: Dict[str, Type[SEInvalidPluginSkillException]] = {
        "name": SEPluginSkillInvalidName,
        "text": SEPluginSkillInvalidText,
    }

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in PluginSkill.model_fields.values())
        with pytest.raises(ValidationError):
            PluginSkill.model_validate({})

    def test_full_valid_construction(self) -> None:
        skill = PluginSkill.model_validate({**self.DATA, "name": "  ticket-plan\n"})

        assert skill.name == "ticket-plan"
        assert skill.text == self.DATA["text"]

    def test_the_text_is_kept_as_it_is(self) -> None:
        text = "\n  Body with its own spacing.  \n\n"

        assert PluginSkill.model_validate({**self.DATA, "text": text}).text == text

    @pytest.mark.parametrize("field", ["name", "text"])
    def test_none_becomes_the_default(self, field: str) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            PluginSkill.model_validate({**self.DATA, field: None})

    @pytest.mark.parametrize("field", ["name", "text"])
    @pytest.mark.parametrize("value", ["", "   \n", 1, True, ["skill"]])
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            PluginSkill.model_validate({**self.DATA, field: value})

    @pytest.mark.parametrize("value", ["Install", "my_skill", "my skill", "-skill", "skill-", "my--skill", "a/b"])
    def test_a_name_that_is_not_kebab_case_is_refused(self, value: str) -> None:
        with pytest.raises(SEPluginSkillInvalidName):
            PluginSkill.model_validate({**self.DATA, "name": value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            PluginSkill.model_validate({**self.DATA, "colour": "red"})

    def test_round_trip(self) -> None:
        skill = PluginSkill.model_validate(self.DATA)

        dumped = json.loads(json.dumps(skill.model_dump()))

        assert dumped == self.DATA
        assert PluginSkill.model_validate(dumped) == skill

    def test_a_skill_cannot_be_changed(self) -> None:
        skill = PluginSkill.model_validate(self.DATA)

        with pytest.raises(ValidationError):
            skill.name = "other"
