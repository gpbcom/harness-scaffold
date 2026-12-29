from __future__ import annotations

# Standard library imports
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.engine.brief.violation.enums import BriefViolationKind
from hscaffold.model.engine.brief.violation.exception import (
    SEBriefViolationInvalidKind,
    SEBriefViolationInvalidPlaceholder,
    SEBriefViolationInvalidTemplate,
    SEInvalidBriefViolationException,
)
from hscaffold.model.engine.brief.violation.violation import BriefViolation

Values = Dict[str, Union[JsonValue, BriefViolationKind]]


class TestBriefViolation:
    @pytest.fixture
    def values(self) -> Values:
        return {"template": "ticket/run/worker.md", "placeholder": "brief", "kind": "outside-block"}

    @pytest.mark.parametrize("missing", ["template", "placeholder", "kind"])
    def test_defaults(self, values: Values, missing: str) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            BriefViolation.model_validate(values)

    def test_full_valid_construction(self) -> None:
        violation = BriefViolation.model_validate(
            {"template": "  ticket/run/worker.md ", "placeholder": "\tbrief\n", "kind": "unclosed-block"}
        )
        assert violation.template == "ticket/run/worker.md"
        assert violation.placeholder == "brief"
        assert violation.kind is BriefViolationKind.UNCLOSED_BLOCK

    def test_a_kind_given_as_an_enum_member_is_kept(self, values: Values) -> None:
        values["kind"] = BriefViolationKind.NO_TEMPLATE
        assert BriefViolation.model_validate(values).kind is BriefViolationKind.NO_TEMPLATE

    @pytest.mark.parametrize("kind", list(BriefViolationKind))
    def test_a_kind_given_by_its_value_is_read(self, values: Values, kind: BriefViolationKind) -> None:
        values["kind"] = kind.value
        assert BriefViolation.model_validate(values).kind is kind

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("template", SEBriefViolationInvalidTemplate),
            ("placeholder", SEBriefViolationInvalidPlaceholder),
            ("kind", SEBriefViolationInvalidKind),
        ],
    )
    def test_none_becomes_the_default(
        self, values: Values, field: str, exception: Type[SEInvalidBriefViolationException]
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            BriefViolation.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("template", "", SEBriefViolationInvalidTemplate),
            ("template", "   ", SEBriefViolationInvalidTemplate),
            ("template", 7, SEBriefViolationInvalidTemplate),
            ("template", True, SEBriefViolationInvalidTemplate),
            ("placeholder", "", SEBriefViolationInvalidPlaceholder),
            ("placeholder", "   ", SEBriefViolationInvalidPlaceholder),
            ("placeholder", 7, SEBriefViolationInvalidPlaceholder),
            ("placeholder", True, SEBriefViolationInvalidPlaceholder),
            ("kind", "", SEBriefViolationInvalidKind),
            ("kind", "outside_block", SEBriefViolationInvalidKind),
            ("kind", "OUTSIDE_BLOCK", SEBriefViolationInvalidKind),
            ("kind", 3, SEBriefViolationInvalidKind),
            ("kind", True, SEBriefViolationInvalidKind),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: Union[str, int, bool],
        exception: Type[SEInvalidBriefViolationException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            BriefViolation.model_validate(values)

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            BriefViolation.model_validate(values)

    def test_round_trip(self, values: Values) -> None:
        violation = BriefViolation.model_validate(values)
        assert BriefViolation.model_validate(violation.model_dump()) == violation

    def test_the_model_is_frozen(self, values: Values) -> None:
        violation = BriefViolation.model_validate(values)
        with pytest.raises(ValidationError):
            violation.template = "other.md"

    def test_the_message_names_the_template_the_placeholder_and_the_kind(self, values: Values) -> None:
        violation = BriefViolation.model_validate(values)
        assert violation.message == "ticket/run/worker.md: brief: outside-block"

    @pytest.mark.parametrize(
        "exception",
        [SEBriefViolationInvalidKind, SEBriefViolationInvalidPlaceholder, SEBriefViolationInvalidTemplate],
    )
    def test_every_field_exception_is_a_usage_error_of_the_model(
        self, exception: Type[SEInvalidBriefViolationException]
    ) -> None:
        error = exception("Invalid field: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidBriefViolationException)
        assert isinstance(error, SEInvalidModelException)
        assert error.exit_code == ExitCode.USAGE
