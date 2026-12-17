from __future__ import annotations

# Standard library imports
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.engine.managed.override.enums import OverrideMode
from hscaffold.model.engine.managed.override.exception import (
    SEInvalidOverrideException,
    SEOverrideInvalidContent,
    SEOverrideInvalidMode,
    SEOverrideInvalidPath,
)
from hscaffold.model.engine.managed.override.override import Override

Values = Dict[str, Union[str, int, bool, OverrideMode, None]]


class TestOverride:
    @pytest.fixture
    def values(self) -> Values:
        return {"path": "docs/README.md", "content": "text"}

    def test_defaults(self, values: Values) -> None:
        override = Override.model_validate(values)
        assert override.mode is OverrideMode.REPLACE

    @pytest.mark.parametrize("missing", ["path", "content"])
    def test_a_missing_required_field_is_refused(self, values: Values, missing: str) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            Override.model_validate(values)

    def test_full_valid_construction(self) -> None:
        override = Override.model_validate({"path": "  a/b.txt  ", "mode": "extend", "content": "  kept as is \n"})
        assert override.path == "a/b.txt"
        assert override.mode is OverrideMode.EXTEND
        assert override.content == "  kept as is \n"

    def test_a_mode_given_as_an_enum_member_is_kept(self, values: Values) -> None:
        values["mode"] = OverrideMode.EXTEND
        assert Override.model_validate(values).mode is OverrideMode.EXTEND

    def test_none_becomes_the_default(self, values: Values) -> None:
        values["mode"] = None
        assert Override.model_validate(values).mode is OverrideMode.REPLACE

    def test_a_path_with_backslashes_becomes_slashes(self, values: Values) -> None:
        values["path"] = "docs\\sub\\file.md"
        assert Override.model_validate(values).path == "docs/sub/file.md"

    def test_an_empty_content_is_accepted_and_kept(self, values: Values) -> None:
        values["content"] = ""
        assert Override.model_validate(values).content == ""

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "/etc/x", SEOverrideInvalidPath),
            ("path", "C:/x", SEOverrideInvalidPath),
            ("path", "C:\\x", SEOverrideInvalidPath),
            ("path", "../x", SEOverrideInvalidPath),
            ("path", "a/../x", SEOverrideInvalidPath),
            ("path", "a\\..\\x", SEOverrideInvalidPath),
            ("path", "", SEOverrideInvalidPath),
            ("path", "   ", SEOverrideInvalidPath),
            ("path", True, SEOverrideInvalidPath),
            ("path", 7, SEOverrideInvalidPath),
            ("path", None, SEOverrideInvalidPath),
            ("mode", "merge", SEOverrideInvalidMode),
            ("mode", "", SEOverrideInvalidMode),
            ("mode", 3, SEOverrideInvalidMode),
            ("mode", True, SEOverrideInvalidMode),
            ("content", None, SEOverrideInvalidContent),
            ("content", 7, SEOverrideInvalidContent),
            ("content", True, SEOverrideInvalidContent),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: Union[str, int, bool, None],
        exception: Type[SEInvalidOverrideException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            Override.model_validate(values)

    def test_a_dotted_file_name_is_not_a_parent_segment(self, values: Values) -> None:
        values["path"] = "a/..b/c..d"
        assert Override.model_validate(values).path == "a/..b/c..d"

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            Override.model_validate(values)

    def test_round_trip(self, values: Values) -> None:
        values["mode"] = "extend"
        override = Override.model_validate(values)
        assert Override.model_validate(override.model_dump()) == override

    def test_the_model_is_frozen(self, values: Values) -> None:
        override = Override.model_validate(values)
        with pytest.raises(ValidationError):
            override.path = "other"

    @pytest.mark.parametrize("exception", [SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath])
    def test_every_field_exception_is_a_usage_error_of_the_model(
        self, exception: Type[SEInvalidOverrideException]
    ) -> None:
        error = exception("Invalid field: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidOverrideException)
        assert error.exit_code == ExitCode.USAGE

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidOverrideException, SEInvalidModelException)
