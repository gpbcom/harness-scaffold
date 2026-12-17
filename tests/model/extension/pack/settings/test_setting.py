from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.pack.settings.exception import (
    SEInvalidPackSettingException,
    SEPackSettingInvalidCommand,
    SEPackSettingInvalidFile,
    SEPackSettingInvalidLine,
    SEPackSettingInvalidStatement,
)
from hscaffold.model.extension.pack.settings.setting import PackSetting


class TestPackSetting:
    @pytest.fixture
    def values(self) -> Dict[str, Union[str, int, float, bool, None]]:
        return {
            "statement": "Lines are at most 120 characters.",
            "file": "pyproject.toml",
            "line": 12,
            "command": "ruff check",
        }

    def test_defaults(self, values: Dict[str, Union[str, int, float, bool, None]]) -> None:
        assert PackSetting.LINE_MIN == 1
        assert PackSetting.model_validate(values).line == 12

    @pytest.mark.parametrize("missing", ["statement", "file", "line", "command"])
    def test_a_missing_required_field_is_refused(
        self, values: Dict[str, Union[str, int, float, bool, None]], missing: str
    ) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            PackSetting.model_validate(values)

    def test_full_valid_construction(self) -> None:
        setting = PackSetting.model_validate(
            {
                "statement": "  Lines are short. ",
                "file": " config/ruff.toml ",
                "line": 1,
                "command": "  ruff check ",
            }
        )
        assert setting.statement == "Lines are short."
        assert setting.file == "config/ruff.toml"
        assert setting.line == 1
        assert setting.command == "ruff check"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("statement", SEPackSettingInvalidStatement),
            ("file", SEPackSettingInvalidFile),
            ("line", SEPackSettingInvalidLine),
            ("command", SEPackSettingInvalidCommand),
        ],
    )
    def test_none_becomes_the_default(
        self,
        values: Dict[str, Union[str, int, float, bool, None]],
        field: str,
        exception: Type[SEInvalidPackSettingException],
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            PackSetting.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("statement", True, SEPackSettingInvalidStatement),
            ("statement", 7, SEPackSettingInvalidStatement),
            ("statement", "", SEPackSettingInvalidStatement),
            ("statement", "   ", SEPackSettingInvalidStatement),
            ("file", True, SEPackSettingInvalidFile),
            ("file", 7, SEPackSettingInvalidFile),
            ("file", "", SEPackSettingInvalidFile),
            ("file", "   ", SEPackSettingInvalidFile),
            ("file", ".", SEPackSettingInvalidFile),
            ("file", "/etc/ruff.toml", SEPackSettingInvalidFile),
            ("file", "../ruff.toml", SEPackSettingInvalidFile),
            ("line", True, SEPackSettingInvalidLine),
            ("line", 0, SEPackSettingInvalidLine),
            ("line", -3, SEPackSettingInvalidLine),
            ("line", "12", SEPackSettingInvalidLine),
            ("line", 1.5, SEPackSettingInvalidLine),
            ("command", True, SEPackSettingInvalidCommand),
            ("command", 7, SEPackSettingInvalidCommand),
            ("command", "", SEPackSettingInvalidCommand),
            ("command", "   ", SEPackSettingInvalidCommand),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, Union[str, int, float, bool, None]],
        field: str,
        value: Union[str, int, float, bool],
        exception: Type[SEInvalidPackSettingException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            PackSetting.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, Union[str, int, float, bool, None]]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            PackSetting.model_validate(values)

    def test_round_trip(self, values: Dict[str, Union[str, int, float, bool, None]]) -> None:
        setting = PackSetting.model_validate(values)
        assert PackSetting.model_validate(setting.model_dump()) == setting

    def test_the_model_is_frozen(self, values: Dict[str, Union[str, int, float, bool, None]]) -> None:
        setting = PackSetting.model_validate(values)
        with pytest.raises(ValidationError):
            setting.line = 2

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidPackSettingException, SEInvalidModelException)
