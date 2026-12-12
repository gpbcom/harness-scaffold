from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.exceptions import SEInvalidModelException
from hscaffold.models.rules.enforcers.enforcer import Enforcer
from hscaffold.models.rules.enforcers.exceptions import (
    SEEnforcerInvalidKind,
    SEEnforcerInvalidPath,
    SEEnforcerInvalidWhat,
    SEInvalidEnforcerException,
)
from hscaffold.models.rules.enums import EnforcerKind


def _data() -> Dict[str, JsonValue]:
    return {"kind": "hook", "path": ".claude/hooks/format_edited.py", "what": "Formats each edited file."}


class TestEnforcer:
    def test_defaults(self) -> None:
        enforcer = Enforcer.model_validate(_data())

        assert enforcer.kind is EnforcerKind.HOOK
        assert enforcer.path == ".claude/hooks/format_edited.py"
        assert enforcer.what == "Formats each edited file."

    def test_full_valid_construction(self) -> None:
        enforcer = Enforcer(kind=EnforcerKind.TEST, path="  tests/a/test_b.py ", what="  Fails without the fix. ")

        assert enforcer.kind is EnforcerKind.TEST
        assert enforcer.path == "tests/a/test_b.py"
        assert enforcer.what == "Fails without the fix."

    def test_none_becomes_the_default(self) -> None:
        data = _data()
        data["what"] = None

        with pytest.raises(SEEnforcerInvalidWhat):
            Enforcer.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "robot", SEEnforcerInvalidKind),
            ("kind", "", SEEnforcerInvalidKind),
            ("kind", 5, SEEnforcerInvalidKind),
            ("kind", True, SEEnforcerInvalidKind),
            ("kind", None, SEEnforcerInvalidKind),
            ("path", "", SEEnforcerInvalidPath),
            ("path", "   ", SEEnforcerInvalidPath),
            ("path", 5, SEEnforcerInvalidPath),
            ("path", True, SEEnforcerInvalidPath),
            ("path", "/etc/passwd", SEEnforcerInvalidPath),
            ("path", "\\etc\\passwd", SEEnforcerInvalidPath),
            ("path", "C:/tools/run.py", SEEnforcerInvalidPath),
            ("path", "C:\\tools\\run.py", SEEnforcerInvalidPath),
            ("path", "../outside.py", SEEnforcerInvalidPath),
            ("path", "a/../../b.py", SEEnforcerInvalidPath),
            ("path", "a\\..\\b.py", SEEnforcerInvalidPath),
            ("what", "", SEEnforcerInvalidWhat),
            ("what", "   ", SEEnforcerInvalidWhat),
            ("what", "Two\nlines", SEEnforcerInvalidWhat),
            ("what", 5, SEEnforcerInvalidWhat),
            ("what", True, SEEnforcerInvalidWhat),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = _data()
        data[field] = value

        with pytest.raises(exception):
            Enforcer.model_validate(data)

    @pytest.mark.parametrize("exception", [SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidWhat])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidEnforcerException)
        assert issubclass(SEInvalidEnforcerException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = _data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            Enforcer.model_validate(data)

    def test_a_missing_required_field_is_refused(self) -> None:
        data = _data()
        del data["path"]

        with pytest.raises(ValidationError):
            Enforcer.model_validate(data)

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        enforcer = Enforcer.model_validate(_data())

        with pytest.raises(ValidationError):
            enforcer.path = "other.py"

    def test_round_trip(self) -> None:
        enforcer = Enforcer.model_validate(_data())

        assert Enforcer.model_validate(enforcer.model_dump()) == enforcer
        assert Enforcer.model_validate_json(enforcer.model_dump_json()) == enforcer

    @pytest.mark.parametrize("kind", list(EnforcerKind))
    def test_a_kind_is_accepted_as_its_string_value(self, kind: EnforcerKind) -> None:
        data = _data()
        data["kind"] = kind.value

        assert Enforcer.model_validate(data).kind is kind

    def test_a_path_with_backslashes_is_stored_with_forward_slashes(self) -> None:
        data = _data()
        data["path"] = ".claude\\hooks\\format_edited.py"

        assert Enforcer.model_validate(data).path == ".claude/hooks/format_edited.py"

    def test_a_dotted_file_name_is_not_a_parent_segment(self) -> None:
        data = _data()
        data["path"] = "docs/..notes/a..b.md"

        assert Enforcer.model_validate(data).path == "docs/..notes/a..b.md"
