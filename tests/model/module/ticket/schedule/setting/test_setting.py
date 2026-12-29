from __future__ import annotations

# Standard library imports
import re
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.schedule.kind.kind import AreaKind
from hscaffold.model.module.ticket.schedule.setting.exception import (
    SEGanttSettingsDuplicateKind,
    SEGanttSettingsInvalidAreaKinds,
    SEGanttSettingsInvalidCalendarDays,
    SEGanttSettingsInvalidCalibrationMinTickets,
    SEGanttSettingsInvalidUnlockedLanes,
    SEInvalidGanttSettingsException,
)
from hscaffold.model.module.ticket.schedule.setting.setting import GanttSettings


def an_area(kind: str) -> Dict[str, JsonValue]:
    return {"kind": kind, "label": kind, "pattern": f"^{kind}/"}


def valid_data() -> Dict[str, JsonValue]:
    return {
        "calibration-min-tickets": 4,
        "unlocked-lanes": 2,
        "calendar-days": 90,
        "area-kinds": [an_area("helm"), an_area("sdk")],
    }


class TestGanttSettings:
    def test_defaults(self) -> None:
        settings = GanttSettings.model_validate({})

        assert settings.calibration_min_tickets == 3
        assert settings.unlocked_lanes == 6
        assert settings.calendar_days == 400
        assert settings.area_kinds == []

    def test_full_valid_construction(self) -> None:
        settings = GanttSettings.model_validate(valid_data())

        assert settings.calibration_min_tickets == 4
        assert settings.unlocked_lanes == 2
        assert settings.calendar_days == 90
        assert [area.kind for area in settings.area_kinds] == ["helm", "sdk"]
        assert all(isinstance(area, AreaKind) for area in settings.area_kinds)

    def test_the_field_names_are_also_accepted(self) -> None:
        settings = GanttSettings.model_validate(
            {"calibration_min_tickets": 1, "unlocked_lanes": 1, "calendar_days": 1, "area_kinds": []}
        )

        assert settings.calibration_min_tickets == 1
        assert settings.unlocked_lanes == 1
        assert settings.calendar_days == 1

    @pytest.mark.parametrize(
        ("key", "name", "default"),
        [
            ("calibration-min-tickets", "calibration_min_tickets", 3),
            ("unlocked-lanes", "unlocked_lanes", 6),
            ("calendar-days", "calendar_days", 400),
            ("area-kinds", "area_kinds", []),
        ],
    )
    def test_none_becomes_the_default(self, key: str, name: str, default: JsonValue) -> None:
        settings = GanttSettings.model_validate({**valid_data(), key: None})

        assert getattr(settings, name) == default

    @pytest.mark.parametrize(
        ("key", "value", "exception"),
        [
            ("calibration-min-tickets", 0, SEGanttSettingsInvalidCalibrationMinTickets),
            ("calibration-min-tickets", True, SEGanttSettingsInvalidCalibrationMinTickets),
            ("calibration-min-tickets", 1.5, SEGanttSettingsInvalidCalibrationMinTickets),
            ("calibration-min-tickets", "3", SEGanttSettingsInvalidCalibrationMinTickets),
            ("unlocked-lanes", 0, SEGanttSettingsInvalidUnlockedLanes),
            ("unlocked-lanes", True, SEGanttSettingsInvalidUnlockedLanes),
            ("unlocked-lanes", "6", SEGanttSettingsInvalidUnlockedLanes),
            ("calendar-days", 0, SEGanttSettingsInvalidCalendarDays),
            ("calendar-days", True, SEGanttSettingsInvalidCalendarDays),
            ("calendar-days", "400", SEGanttSettingsInvalidCalendarDays),
            ("area-kinds", "helm", SEGanttSettingsInvalidAreaKinds),
            ("area-kinds", {"kind": "helm"}, SEGanttSettingsInvalidAreaKinds),
            ("area-kinds", 5, SEGanttSettingsInvalidAreaKinds),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            GanttSettings.model_validate({**valid_data(), key: value})

    def test_two_entries_of_one_kind_are_refused(self) -> None:
        with pytest.raises(SEGanttSettingsDuplicateKind):
            GanttSettings.model_validate({"area-kinds": [an_area("helm"), an_area("helm")]})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GanttSettings.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        settings = GanttSettings.model_validate(valid_data())

        assert GanttSettings.model_validate(settings.model_dump()) == settings
        assert GanttSettings.model_validate_json(settings.model_dump_json()) == settings

    def test_the_shipped_section_loads(self) -> None:
        settings = GanttSettings.model_validate(AppConfigFile().section("board-gantt"))

        assert settings.calibration_min_tickets == 3
        assert settings.area_kinds
        patterns = {area.kind: area.pattern for area in settings.area_kinds}
        assert re.search(patterns["front-end"], "frontend/app")

    def test_the_model_is_frozen(self) -> None:
        settings = GanttSettings.model_validate(valid_data())

        with pytest.raises(ValidationError):
            settings.calendar_days = 3

    @pytest.mark.parametrize(
        "exception",
        [
            SEGanttSettingsDuplicateKind,
            SEGanttSettingsInvalidAreaKinds,
            SEGanttSettingsInvalidCalendarDays,
            SEGanttSettingsInvalidCalibrationMinTickets,
            SEGanttSettingsInvalidUnlockedLanes,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidGanttSettingsException)
        assert issubclass(SEInvalidGanttSettingsException, SEInvalidModelException)
