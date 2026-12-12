from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.models.specs.spec_templates.enums import SpecTemplateKind
from hscaffold.models.specs.spec_templates.exceptions import (
    SESpecTemplateInvalidFile,
    SESpecTemplateInvalidId,
    SESpecTemplateInvalidKind,
    SESpecTemplateInvalidRequiredSections,
    SESpecTemplateInvalidTarget,
    SESpecTemplateInvalidVersion,
)
from hscaffold.models.specs.spec_templates.spec_template import SpecTemplate


class TestSpecTemplate:
    VALID: ClassVar[Dict[str, JsonValue]] = {
        "id": "use-case",
        "version": "1",
        "kind": "page",
        "file": "use-case.md",
        "target": "02-functional/use-case.md",
    }

    def _with(self, **changes: JsonValue) -> Dict[str, JsonValue]:
        return {**self.VALID, **changes}

    def test_defaults(self) -> None:
        template = SpecTemplate.model_validate(self.VALID)

        assert template.required_sections == []
        assert template.kind is SpecTemplateKind.PAGE

    def test_full_valid_construction(self) -> None:
        aliased: Dict[str, JsonValue] = {
            **self._with(id="  flow-chart ", version=" 2 ", kind=SpecTemplateKind.README),
            "required-sections": [" ## Purpose ", "## Flow"],
        }
        by_alias = SpecTemplate.model_validate(aliased)
        by_name = SpecTemplate.model_validate(
            self._with(
                id="flow-chart",
                version="2",
                kind="readme",
                required_sections=["## Purpose", "## Flow"],
            )
        )

        assert by_alias == by_name
        assert by_alias.id == "flow-chart"
        assert by_alias.version == "2"
        assert by_alias.kind is SpecTemplateKind.README
        assert by_alias.required_sections == ["## Purpose", "## Flow"]

    def test_none_becomes_the_default(self) -> None:
        template = SpecTemplate.model_validate(self._with(**{"required-sections": None}))

        assert template.required_sections == []

    @pytest.mark.parametrize(
        ("values", "exception"),
        [
            ({"id": "Use_Case"}, SESpecTemplateInvalidId),
            ({"id": "use--case"}, SESpecTemplateInvalidId),
            ({"id": ""}, SESpecTemplateInvalidId),
            ({"id": True}, SESpecTemplateInvalidId),
            ({"version": True}, SESpecTemplateInvalidVersion),
            ({"version": "  "}, SESpecTemplateInvalidVersion),
            ({"version": ""}, SESpecTemplateInvalidVersion),
            ({"kind": "folder"}, SESpecTemplateInvalidKind),
            ({"kind": ""}, SESpecTemplateInvalidKind),
            ({"kind": True}, SESpecTemplateInvalidKind),
            ({"file": ""}, SESpecTemplateInvalidFile),
            ({"file": "  "}, SESpecTemplateInvalidFile),
            ({"file": True}, SESpecTemplateInvalidFile),
            ({"file": 3}, SESpecTemplateInvalidFile),
            ({"file": "/etc/use-case.md"}, SESpecTemplateInvalidFile),
            ({"file": "a\\b.md"}, SESpecTemplateInvalidFile),
            ({"file": "C:/use-case.md"}, SESpecTemplateInvalidFile),
            ({"file": "a//b.md"}, SESpecTemplateInvalidFile),
            ({"file": "./b.md"}, SESpecTemplateInvalidFile),
            ({"file": "a/../b.md"}, SESpecTemplateInvalidFile),
            ({"target": ""}, SESpecTemplateInvalidTarget),
            ({"target": True}, SESpecTemplateInvalidTarget),
            ({"target": "/abs/page.md"}, SESpecTemplateInvalidTarget),
            ({"target": "a\\page.md"}, SESpecTemplateInvalidTarget),
            ({"target": "c:page.md"}, SESpecTemplateInvalidTarget),
            ({"target": "a//page.md"}, SESpecTemplateInvalidTarget),
            ({"target": "a/./page.md"}, SESpecTemplateInvalidTarget),
            ({"target": "../page.md"}, SESpecTemplateInvalidTarget),
            ({"required-sections": ["Purpose"]}, SESpecTemplateInvalidRequiredSections),
            ({"required-sections": ["### Purpose"]}, SESpecTemplateInvalidRequiredSections),
            ({"required-sections": [3]}, SESpecTemplateInvalidRequiredSections),
            ({"required-sections": "## Purpose"}, SESpecTemplateInvalidRequiredSections),
        ],
    )
    def test_rejects_bad_values(self, values: Dict[str, JsonValue], exception: type) -> None:
        with pytest.raises(exception):
            SpecTemplate.model_validate(self._with(**values))

    def test_a_refused_field_names_the_field_and_the_value(self) -> None:
        with pytest.raises(SESpecTemplateInvalidId) as error:
            SpecTemplate.model_validate(self._with(id="Bad_Id"))

        assert "Invalid id: 'Bad_Id'." in error.value.cause

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            SpecTemplate.model_validate(self._with(colour="red"))

    def test_round_trip(self) -> None:
        sections: List[JsonValue] = ["## Purpose", "## Flow"]
        template = SpecTemplate.model_validate(self._with(**{"required-sections": sections}))

        dumped = template.model_dump(by_alias=True)

        assert dumped["required-sections"] == sections
        assert SpecTemplate.model_validate(dumped) == template
