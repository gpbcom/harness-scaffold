from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.engine.brief.untrusted.exception import (
    SEUntrustedTemplateInvalidFields,
    SEUntrustedTemplateInvalidPath,
)
from hscaffold.model.engine.brief.untrusted.template.template import UntrustedTemplate


class TestUntrustedTemplate:
    def test_defaults(self) -> None:
        assert all(field.is_required() for field in UntrustedTemplate.model_fields.values())
        with pytest.raises(ValidationError):
            UntrustedTemplate.model_validate({})

    def test_full_valid_construction(self) -> None:
        entry = UntrustedTemplate.model_validate(
            {"path": "  ticket/run/worker.md \n", "fields": [" brief ", "\treview-comment\n"]}
        )
        assert entry.path == "ticket/run/worker.md"
        assert entry.fields == ["brief", "review-comment"]

    def test_a_dotted_file_name_is_not_a_dot_segment(self) -> None:
        assert UntrustedTemplate(path=".ticket/..worker.md", fields=["brief"]).path == ".ticket/..worker.md"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEUntrustedTemplateInvalidPath):
            UntrustedTemplate.model_validate({"path": None, "fields": ["brief"]})
        with pytest.raises(SEUntrustedTemplateInvalidFields):
            UntrustedTemplate.model_validate({"path": "worker.md", "fields": None})

    @pytest.mark.parametrize(
        "path",
        [
            7,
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
    def test_rejects_bad_values(self, path: JsonValue) -> None:
        with pytest.raises(SEUntrustedTemplateInvalidPath):
            UntrustedTemplate.model_validate({"path": path, "fields": ["brief"]})

    @pytest.mark.parametrize(
        "names",
        [
            "",
            "brief",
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
        with pytest.raises(SEUntrustedTemplateInvalidFields):
            UntrustedTemplate.model_validate({"path": "worker.md", "fields": names})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            UntrustedTemplate.model_validate({"path": "worker.md", "fields": ["brief"], "colour": "red"})

    def test_round_trip(self) -> None:
        entry = UntrustedTemplate(path="worker.md", fields=["brief"])
        assert UntrustedTemplate.model_validate(entry.model_dump()) == entry
