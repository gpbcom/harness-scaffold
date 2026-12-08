from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.exceptions import SEInvalidModelException
from hscaffold.models.language_packs.recognitions.exceptions import (
    SEInvalidPackRecognitionException,
    SEPackRecognitionInvalidFolders,
    SEPackRecognitionInvalidPackageManager,
)
from hscaffold.models.language_packs.recognitions.recognition import PackRecognition


class TestPackRecognition:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"folders": ["."]}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        recognition = PackRecognition.model_validate(values)
        assert recognition.folders == ["."]
        assert recognition.package_manager is None

    def test_full_valid_construction(self) -> None:
        recognition = PackRecognition.model_validate(
            {"folders": [" . ", " services/api ", "tools"], "package_manager": " fakepm "}
        )
        assert recognition.folders == [".", "services/api", "tools"]
        assert recognition.package_manager == "fakepm"

    def test_none_becomes_the_default(self, values: Dict[str, JsonValue]) -> None:
        values["package_manager"] = None
        assert PackRecognition.model_validate(values).package_manager is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("folders", [], SEPackRecognitionInvalidFolders),
            ("folders", None, SEPackRecognitionInvalidFolders),
            ("folders", ".", SEPackRecognitionInvalidFolders),
            ("folders", [""], SEPackRecognitionInvalidFolders),
            ("folders", ["   "], SEPackRecognitionInvalidFolders),
            ("folders", ["/abs/path"], SEPackRecognitionInvalidFolders),
            ("folders", [".."], SEPackRecognitionInvalidFolders),
            ("folders", ["../outside"], SEPackRecognitionInvalidFolders),
            ("folders", ["a/../../b"], SEPackRecognitionInvalidFolders),
            ("folders", [".", "."], SEPackRecognitionInvalidFolders),
            ("folders", ["app", " app "], SEPackRecognitionInvalidFolders),
            ("folders", [True], SEPackRecognitionInvalidFolders),
            ("folders", [3], SEPackRecognitionInvalidFolders),
            ("package_manager", "", SEPackRecognitionInvalidPackageManager),
            ("package_manager", "   ", SEPackRecognitionInvalidPackageManager),
            ("package_manager", True, SEPackRecognitionInvalidPackageManager),
            ("package_manager", 7, SEPackRecognitionInvalidPackageManager),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: type,
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            PackRecognition.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            PackRecognition.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        values["folders"] = [".", "app"]
        values["package_manager"] = "fakepm"
        recognition = PackRecognition.model_validate(values)
        assert PackRecognition.model_validate(recognition.model_dump()) == recognition

    def test_a_missing_folders_field_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            PackRecognition.model_validate({})

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        recognition = PackRecognition.model_validate(values)
        with pytest.raises(ValidationError):
            recognition.folders = ["app"]

    @pytest.mark.parametrize("exception", [SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager])
    def test_each_exception_is_an_invalid_model_exception(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidPackRecognitionException)
        assert issubclass(SEInvalidPackRecognitionException, SEInvalidModelException)
