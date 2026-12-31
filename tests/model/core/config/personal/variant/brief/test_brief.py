from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.config.personal.variant.brief.brief import VariantBrief
from hscaffold.model.core.config.personal.variant.brief.exception import (
    SEVariantBriefInvalidKind,
    SEVariantBriefInvalidText,
)
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class TestVariantBrief:
    def test_defaults(self) -> None:
        assert VariantBrief.model_fields["kind"].is_required()
        assert VariantBrief.model_fields["text"].is_required()

    def test_full_valid_construction(self) -> None:
        brief = VariantBrief.model_validate({"kind": "reviewer", "text": "  Check the names first.  "})

        assert brief.kind is AgentKind.REVIEWER
        assert brief.text == "Check the names first."

    @pytest.mark.parametrize(
        ("field", "error"),
        [("kind", SEVariantBriefInvalidKind), ("text", SEVariantBriefInvalidText)],
    )
    def test_none_becomes_the_default(self, field: str, error: Type[Exception]) -> None:
        values = {"kind": "reviewer", "text": "Check the names first."}

        with pytest.raises(error):
            VariantBrief.model_validate({**values, field: None})

    @pytest.mark.parametrize("value", ["", "   ", "\n\t", True, 7, ["text"]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEVariantBriefInvalidText):
            VariantBrief.model_validate({"kind": "reviewer", "text": value})

    @pytest.mark.parametrize("value", ["", "oracle", "Reviewer", True, 7])
    def test_an_unknown_kind_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEVariantBriefInvalidKind):
            VariantBrief.model_validate({"kind": value, "text": "Check the names first."})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            VariantBrief.model_validate({"kind": "reviewer", "text": "Check the names.", "model": "any"})

    def test_round_trip(self) -> None:
        brief = VariantBrief(kind=AgentKind.PLANNER, text="Keep the tasks small.")

        assert VariantBrief.model_validate(brief.model_dump()) == brief
