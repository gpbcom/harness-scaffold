from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.engine.brief.untrusted.exception import (
    SEInvalidUntrustedBriefsException,
    SEUntrustedBriefsInvalidTemplates,
)
from hscaffold.model.engine.brief.untrusted.template.template import UntrustedTemplate
from hscaffold.model.engine.brief.untrusted.untrusted import UntrustedBriefs


class TestUntrustedBriefs:
    def test_defaults(self) -> None:
        assert UntrustedBriefs().templates == []

    def test_full_valid_construction(self) -> None:
        catalogue = UntrustedBriefs.model_validate(
            {
                "templates": [
                    {"path": "ticket/run/worker.md", "fields": ["brief", "review-comment"]},
                    {"path": "plan.md", "fields": ["issue-2"]},
                ]
            }
        )
        assert catalogue.templates == [
            UntrustedTemplate(path="ticket/run/worker.md", fields=["brief", "review-comment"]),
            UntrustedTemplate(path="plan.md", fields=["issue-2"]),
        ]

    def test_the_fields_of_a_template_are_those_of_its_entry(self) -> None:
        catalogue = UntrustedBriefs.model_validate({"templates": [{"path": "plan.md", "fields": ["issue"]}]})
        assert catalogue.fields_of("plan.md") == ["issue"]
        assert catalogue.fields_of("worker.md") == []

    def test_none_becomes_the_default(self) -> None:
        assert UntrustedBriefs.model_validate({"templates": None}).templates == []

    @pytest.mark.parametrize("templates", ["worker.md", {"worker.md": ["brief"]}, 7, True, ["worker.md"], [7]])
    def test_rejects_bad_values(self, templates: JsonValue) -> None:
        with pytest.raises(SEUntrustedBriefsInvalidTemplates):
            UntrustedBriefs.model_validate({"templates": templates})

    def test_two_entries_with_the_same_path_are_refused(self) -> None:
        entries = [{"path": "plan.md", "fields": ["issue"]}, {"path": " plan.md ", "fields": ["body"]}]
        with pytest.raises(SEUntrustedBriefsInvalidTemplates):
            UntrustedBriefs.model_validate({"templates": entries})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            UntrustedBriefs.model_validate({"templates": [], "colour": "red"})

    def test_round_trip(self) -> None:
        catalogue = UntrustedBriefs.model_validate({"templates": [{"path": "worker.md", "fields": ["brief"]}]})
        assert UntrustedBriefs.model_validate(catalogue.model_dump()) == catalogue

    def test_the_model_is_frozen(self) -> None:
        catalogue = UntrustedBriefs()
        with pytest.raises(ValidationError):
            catalogue.templates = []

    def test_the_field_exception_is_a_usage_error_of_the_model(self) -> None:
        error = SEUntrustedBriefsInvalidTemplates("Invalid templates: 7.", "Must be a list of entries.")
        assert isinstance(error, SEInvalidUntrustedBriefsException)
        assert isinstance(error, SEInvalidModelException)
        assert error.exit_code == ExitCode.USAGE
