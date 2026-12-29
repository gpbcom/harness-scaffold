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
from hscaffold.model.engine.brief.untrusted.untrusted import UntrustedBriefs


class TestUntrustedBriefs:
    def test_defaults(self) -> None:
        assert UntrustedBriefs().templates == {}

    def test_full_valid_construction(self) -> None:
        catalogue = UntrustedBriefs.model_validate(
            {"templates": {"ticket/run/worker.md": ["brief", "review-comment"], "plan.md": ["issue-2"]}}
        )
        assert catalogue.templates == {"ticket/run/worker.md": ["brief", "review-comment"], "plan.md": ["issue-2"]}

    def test_the_keys_and_names_come_back_stripped(self) -> None:
        catalogue = UntrustedBriefs.model_validate(
            {"templates": {"  ticket/run/worker.md \n": [" brief ", "\treview-comment\n"]}}
        )
        assert catalogue.templates == {"ticket/run/worker.md": ["brief", "review-comment"]}

    def test_a_dotted_file_name_is_not_a_dot_segment(self) -> None:
        catalogue = UntrustedBriefs.model_validate({"templates": {".ticket/..worker.md": ["brief"]}})
        assert catalogue.templates == {".ticket/..worker.md": ["brief"]}

    def test_none_becomes_the_default(self) -> None:
        assert UntrustedBriefs.model_validate({"templates": None}).templates == {}

    @pytest.mark.parametrize(
        "templates",
        [
            "worker.md",
            ["worker.md"],
            7,
            True,
            {7: ["brief"]},
        ],
    )
    def test_templates_that_are_not_a_mapping_of_paths_are_refused(self, templates: JsonValue) -> None:
        with pytest.raises(SEUntrustedBriefsInvalidTemplates):
            UntrustedBriefs.model_validate({"templates": templates})

    @pytest.mark.parametrize(
        "path",
        [
            "",
            "   ",
            "ticket/run/worker",
            "ticket/run/worker.txt",
            "/ticket/run/worker.md",
            "ticket\\run\\worker.md",
            "ticket//worker.md",
            "./worker.md",
            "ticket/./worker.md",
            "../worker.md",
            "ticket/../worker.md",
        ],
    )
    def test_rejects_bad_values(self, path: str) -> None:
        with pytest.raises(SEUntrustedBriefsInvalidTemplates):
            UntrustedBriefs.model_validate({"templates": {path: ["brief"]}})

    @pytest.mark.parametrize(
        "names",
        [
            "",
            "brief",
            None,
            7,
            {"brief": "text"},
            [],
            [""],
            ["   "],
            [7],
            [True],
            [None],
            ["brief", 7],
            ["review_comment"],
            ["Brief"],
            ["-brief"],
            ["review--comment"],
            ["brief", "brief"],
            ["brief", " brief "],
        ],
    )
    def test_names_that_are_not_distinct_kebab_case_names_are_refused(self, names: JsonValue) -> None:
        with pytest.raises(SEUntrustedBriefsInvalidTemplates):
            UntrustedBriefs.model_validate({"templates": {"worker.md": names}})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            UntrustedBriefs.model_validate({"templates": {}, "colour": "red"})

    def test_round_trip(self) -> None:
        catalogue = UntrustedBriefs.model_validate({"templates": {"ticket/run/worker.md": ["brief"]}})
        assert UntrustedBriefs.model_validate(catalogue.model_dump()) == catalogue

    def test_the_model_is_frozen(self) -> None:
        catalogue = UntrustedBriefs()
        with pytest.raises(ValidationError):
            catalogue.templates = {}

    def test_the_field_exception_is_a_usage_error_of_the_model(self) -> None:
        error = SEUntrustedBriefsInvalidTemplates("Invalid templates: 7.", "Must be a mapping.")
        assert isinstance(error, SEInvalidUntrustedBriefsException)
        assert isinstance(error, SEInvalidModelException)
        assert error.exit_code == ExitCode.USAGE
