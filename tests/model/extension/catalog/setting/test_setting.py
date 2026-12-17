from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.catalog.enums import ReasoningKind, ReasoningLevel
from hscaffold.model.extension.catalog.setting.exception import (
    SEInvalidReasoningSettingException,
    SEReasoningSettingInvalidKind,
    SEReasoningSettingInvalidLevel,
    SEReasoningSettingInvalidValue,
)
from hscaffold.model.extension.catalog.setting.setting import ReasoningSetting


def a_setting(**changes: JsonValue) -> ReasoningSetting:
    data: Dict[str, JsonValue] = {"level": "high", "kind": "effort", "value": "max"}
    data.update(changes)
    return ReasoningSetting.model_validate(data)


class TestReasoningSetting:
    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("level", SEReasoningSettingInvalidLevel),
            ("kind", SEReasoningSettingInvalidKind),
            ("value", SEReasoningSettingInvalidValue),
        ],
    )
    def test_defaults(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        data: Dict[str, JsonValue] = {"level": "high", "kind": "effort", "value": "max"}
        del data[field]
        with pytest.raises(exception):
            ReasoningSetting.model_validate(data)

    def test_full_valid_construction(self) -> None:
        setting = ReasoningSetting.model_validate(
            {"level": ReasoningLevel.LOW, "kind": ReasoningKind.THINKING_BUDGET, "value": " 1024 "}
        )
        assert setting.level is ReasoningLevel.LOW
        assert setting.kind is ReasoningKind.THINKING_BUDGET
        assert setting.value == "1024"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("level", SEReasoningSettingInvalidLevel),
            ("kind", SEReasoningSettingInvalidKind),
            ("value", SEReasoningSettingInvalidValue),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_setting(**{field: None})

    @pytest.mark.parametrize("level", list(ReasoningLevel))
    def test_every_level_value_is_accepted(self, level: ReasoningLevel) -> None:
        assert a_setting(level=level.value).level is level

    @pytest.mark.parametrize("kind", list(ReasoningKind))
    def test_every_kind_value_is_accepted(self, kind: ReasoningKind) -> None:
        assert a_setting(kind=kind.value).kind is kind

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("level", "extreme", SEReasoningSettingInvalidLevel),
            ("level", "", SEReasoningSettingInvalidLevel),
            ("level", 1, SEReasoningSettingInvalidLevel),
            ("level", True, SEReasoningSettingInvalidLevel),
            ("kind", "budget", SEReasoningSettingInvalidKind),
            ("kind", "", SEReasoningSettingInvalidKind),
            ("kind", 2, SEReasoningSettingInvalidKind),
            ("kind", False, SEReasoningSettingInvalidKind),
            ("value", "", SEReasoningSettingInvalidValue),
            ("value", "   ", SEReasoningSettingInvalidValue),
            ("value", 1024, SEReasoningSettingInvalidValue),
            ("value", True, SEReasoningSettingInvalidValue),
            ("value", ["max"], SEReasoningSettingInvalidValue),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_setting(**{field: bad})

    @pytest.mark.parametrize(
        "exception",
        [SEReasoningSettingInvalidKind, SEReasoningSettingInvalidLevel, SEReasoningSettingInvalidValue],
    )
    def test_every_exception_is_a_reasoning_setting_exception(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidReasoningSettingException)
        assert issubclass(SEInvalidReasoningSettingException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValueError, match="extra"):
            a_setting(budget="1")

    def test_the_model_is_frozen(self) -> None:
        setting = a_setting()
        with pytest.raises(ValidationError):
            setting.value = "low"

    def test_round_trip(self) -> None:
        setting = a_setting()
        assert ReasoningSetting.model_validate(setting.model_dump()) == setting
