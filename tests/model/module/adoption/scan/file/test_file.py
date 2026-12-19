from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.scan.file.exception import (
    SEFileFindingInvalidFileCount,
    SEFileFindingInvalidFoundBy,
    SEFileFindingInvalidPath,
    SEInvalidFileFindingException,
)
from hscaffold.model.module.adoption.scan.file.file import FileFinding


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {"path": "src/app.py"}
    data.update(changes)
    return data


def a_file(**changes: JsonValue) -> FileFinding:
    return FileFinding.model_validate(a_data(**changes))


class TestFileFinding:
    def test_defaults(self) -> None:
        finding = a_file()
        assert finding.path == "src/app.py"
        assert finding.file_count == 1
        assert finding.found_by is None
        assert FileFinding.FILE_COUNT_MIN == 1

    def test_a_missing_path_is_located_at_its_key(self) -> None:
        with pytest.raises(ValidationError) as caught:
            FileFinding.model_validate({})
        assert caught.value.errors()[0]["loc"] == ("path",)

    def test_full_valid_construction(self) -> None:
        finding = FileFinding(path="docs/", file_count=12, found_by="claude-code")
        assert finding.path == "docs/"
        assert finding.file_count == 12
        assert finding.found_by == "claude-code"

    def test_a_field_is_read_by_its_kebab_case_alias_and_its_python_name(self) -> None:
        assert a_file(**{"file-count": 3}).file_count == 3
        assert a_file(file_count=4, found_by="x").found_by == "x"

    @pytest.mark.parametrize(("field", "default"), [("file-count", 1), ("found-by", None)])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        assert getattr(a_file(**{field: None}), field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("path", "", SEFileFindingInvalidPath),
            ("path", "   ", SEFileFindingInvalidPath),
            ("path", "src\\app.py", SEFileFindingInvalidPath),
            ("path", "/etc/passwd", SEFileFindingInvalidPath),
            ("path", "C:/Users/app.py", SEFileFindingInvalidPath),
            ("path", "../app.py", SEFileFindingInvalidPath),
            ("path", "src/../../app.py", SEFileFindingInvalidPath),
            ("path", 3, SEFileFindingInvalidPath),
            ("path", None, SEFileFindingInvalidPath),
            ("file-count", True, SEFileFindingInvalidFileCount),
            ("file-count", 0, SEFileFindingInvalidFileCount),
            ("file-count", -4, SEFileFindingInvalidFileCount),
            ("file-count", 1.5, SEFileFindingInvalidFileCount),
            ("file-count", "3", SEFileFindingInvalidFileCount),
            ("found-by", "", SEFileFindingInvalidFoundBy),
            ("found-by", "  ", SEFileFindingInvalidFoundBy),
            ("found-by", 3, SEFileFindingInvalidFoundBy),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_file(**{field: bad})

    def test_the_message_of_an_exception_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SEFileFindingInvalidFileCount, match="Invalid file-count"):
            a_file(**{"file-count": 0})

    def test_a_text_is_stripped(self) -> None:
        finding = a_file(path="  src/app.py ", **{"found-by": " claude-code "})
        assert finding.path == "src/app.py"
        assert finding.found_by == "claude-code"

    def test_a_folder_path_ends_with_a_slash(self) -> None:
        assert a_file(path="src/").path == "src/"

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_file().file_count = 2

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_file(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        for exception in (SEFileFindingInvalidPath, SEFileFindingInvalidFileCount, SEFileFindingInvalidFoundBy):
            assert issubclass(exception, SEInvalidFileFindingException)
        assert issubclass(SEInvalidFileFindingException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        finding = FileFinding(path="docs/", file_count=12, found_by="claude-code")
        dumped = finding.model_dump(by_alias=True)
        assert dumped["file-count"] == 12
        assert FileFinding.model_validate(dumped) == finding
        assert FileFinding.model_validate_json(finding.model_dump_json(by_alias=True)) == finding
