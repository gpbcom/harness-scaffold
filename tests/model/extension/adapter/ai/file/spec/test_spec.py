from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.file.spec.exception import (
    SEFileSpecInvalidKind,
    SEFileSpecInvalidPath,
    SEFileSpecInvalidRepositoryOnly,
    SEFileSpecInvalidTemplate,
    SEFileSpecInvalidTemplateVersion,
    SEInvalidFileSpecException,
)
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec

VALID = {"kind": "agent", "path": ".claude/agents/a.md", "template": "agent", "template_version": "1"}


class TestFileSpec:
    def test_defaults(self) -> None:
        spec = FileSpec.model_validate(VALID)
        assert spec.repository_only is False

    def test_full_valid_construction(self) -> None:
        spec = FileSpec(
            kind=FileKind.RULE, path="rules/a.md", template="rule", template_version="2", repository_only=True
        )
        assert spec.kind is FileKind.RULE
        assert spec.path == "rules/a.md"
        assert spec.template == "rule"
        assert spec.template_version == "2"
        assert spec.repository_only is True

    def test_none_becomes_the_default(self) -> None:
        assert FileSpec.model_validate({**VALID, "repository_only": None}).repository_only is False

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "unknown", SEFileSpecInvalidKind),
            ("kind", 3, SEFileSpecInvalidKind),
            ("path", "", SEFileSpecInvalidPath),
            ("path", 3, SEFileSpecInvalidPath),
            ("template", "  ", SEFileSpecInvalidTemplate),
            ("template", 3, SEFileSpecInvalidTemplate),
            ("template_version", "", SEFileSpecInvalidTemplateVersion),
            ("template_version", 1, SEFileSpecInvalidTemplateVersion),
            ("repository_only", "yes", SEFileSpecInvalidRepositoryOnly),
            ("repository_only", 1, SEFileSpecInvalidRepositoryOnly),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            FileSpec.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidFileSpecException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidFileSpecException, ValidationError)):
            FileSpec.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        spec = FileSpec.model_validate({**VALID, "repository_only": True})
        assert FileSpec.model_validate(spec.model_dump()) == spec
        assert FileSpec.model_validate_json(spec.model_dump_json()) == spec

    @pytest.mark.parametrize("path", ["../x", "a/../../x", "/etc/x", "~/x", "C:/x", "a\\b"])
    def test_a_path_that_would_leave_the_root_is_refused(self, path: str) -> None:
        with pytest.raises(SEFileSpecInvalidPath):
            FileSpec.model_validate({**VALID, "path": path})

    def test_a_path_is_stripped(self) -> None:
        assert FileSpec.model_validate({**VALID, "path": "  a/b.md "}).path == "a/b.md"

    def test_the_model_is_frozen(self) -> None:
        spec = FileSpec.model_validate(VALID)
        with pytest.raises(ValidationError):
            spec.path = "x"
