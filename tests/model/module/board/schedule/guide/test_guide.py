from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.module.board.schedule.guide.exception import (
    SEInvalidScheduleGuideException,
    SEScheduleGuideInvalidAlwaysAllow,
    SEScheduleGuideInvalidDisplayName,
    SEScheduleGuideInvalidFolder,
    SEScheduleGuideInvalidPermissions,
    SEScheduleGuideInvalidPrompt,
    SEScheduleGuideInvalidSchedule,
    SEScheduleGuideInvalidScheduler,
    SEScheduleGuideInvalidSteps,
    SEScheduleGuideInvalidTaskName,
    SEScheduleGuideInvalidTool,
)
from hscaffold.model.module.board.schedule.guide.guide import ScheduleGuide


class TestScheduleGuide:
    VALID: ClassVar[Dict[str, JsonValue]] = {
        "tool": "claude-code",
        "display-name": "Claude Code",
        "scheduler": "Scheduled tasks",
        "steps": ["Open the app.", "Create the task."],
        "task-name": "hscaffold-babysit",
        "prompt": "Run the board-babysit skill.",
        "folder": "/work/project",
        "schedule": "hourly on weekdays",
        "permissions": ["Run the hscaffold command."],
        "always-allow": ["hscaffold board watch", "hscaffold doctor"],
    }

    @pytest.mark.parametrize(
        "key",
        [
            "tool",
            "display-name",
            "scheduler",
            "steps",
            "task-name",
            "prompt",
            "folder",
            "schedule",
            "permissions",
            "always-allow",
        ],
    )
    def test_defaults(self, key: str) -> None:
        data = {name: value for name, value in self.VALID.items() if name != key}
        with pytest.raises((SEInvalidScheduleGuideException, ValidationError)):
            ScheduleGuide.model_validate(data)

    def test_full_valid_construction(self) -> None:
        guide = ScheduleGuide.model_validate(
            {
                "tool": " claude-code ",
                "display_name": " Claude Code ",
                "scheduler": " Scheduled tasks ",
                "steps": [" Open the app. ", "Create the task."],
                "task_name": " hscaffold-babysit ",
                "prompt": " Run the board-babysit skill. ",
                "folder": " /work/project ",
                "schedule": " hourly on weekdays ",
                "permissions": [" Run the hscaffold command. "],
                "always_allow": [" hscaffold board watch ", "hscaffold doctor"],
            }
        )
        assert guide == ScheduleGuide.model_validate(self.VALID)
        assert (guide.tool, guide.display_name, guide.folder) == ("claude-code", "Claude Code", "/work/project")
        assert guide.steps == ["Open the app.", "Create the task."]

    @pytest.mark.parametrize(
        ("key", "exception"),
        [
            ("tool", SEScheduleGuideInvalidTool),
            ("display-name", SEScheduleGuideInvalidDisplayName),
            ("scheduler", SEScheduleGuideInvalidScheduler),
            ("steps", SEScheduleGuideInvalidSteps),
            ("task-name", SEScheduleGuideInvalidTaskName),
            ("prompt", SEScheduleGuideInvalidPrompt),
            ("folder", SEScheduleGuideInvalidFolder),
            ("schedule", SEScheduleGuideInvalidSchedule),
            ("permissions", SEScheduleGuideInvalidPermissions),
            ("always-allow", SEScheduleGuideInvalidAlwaysAllow),
        ],
    )
    def test_none_becomes_the_default(self, key: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ScheduleGuide.model_validate({**self.VALID, key: None})

    @pytest.mark.parametrize(
        ("key", "bad", "exception"),
        [
            ("tool", "", SEScheduleGuideInvalidTool),
            ("tool", "   ", SEScheduleGuideInvalidTool),
            ("tool", True, SEScheduleGuideInvalidTool),
            ("display-name", "", SEScheduleGuideInvalidDisplayName),
            ("display-name", "   ", SEScheduleGuideInvalidDisplayName),
            ("scheduler", "", SEScheduleGuideInvalidScheduler),
            ("scheduler", "   ", SEScheduleGuideInvalidScheduler),
            ("steps", [], SEScheduleGuideInvalidSteps),
            ("steps", [""], SEScheduleGuideInvalidSteps),
            ("steps", ["   "], SEScheduleGuideInvalidSteps),
            ("steps", "Open the app.", SEScheduleGuideInvalidSteps),
            ("task-name", "", SEScheduleGuideInvalidTaskName),
            ("task-name", "   ", SEScheduleGuideInvalidTaskName),
            ("prompt", "", SEScheduleGuideInvalidPrompt),
            ("prompt", "   ", SEScheduleGuideInvalidPrompt),
            ("folder", "", SEScheduleGuideInvalidFolder),
            ("folder", "   ", SEScheduleGuideInvalidFolder),
            ("schedule", "", SEScheduleGuideInvalidSchedule),
            ("schedule", "   ", SEScheduleGuideInvalidSchedule),
            ("permissions", [""], SEScheduleGuideInvalidPermissions),
            ("permissions", ["   "], SEScheduleGuideInvalidPermissions),
            ("always-allow", [""], SEScheduleGuideInvalidAlwaysAllow),
            ("always-allow", ["   "], SEScheduleGuideInvalidAlwaysAllow),
        ],
    )
    def test_rejects_bad_values(self, key: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ScheduleGuide.model_validate({**self.VALID, key: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ScheduleGuide.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        guide = ScheduleGuide.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            guide.folder = "/work/other"

    def test_round_trip(self) -> None:
        guide = ScheduleGuide.model_validate(self.VALID)
        dumped = guide.model_dump(mode="json")
        assert dumped == self.VALID
        assert ScheduleGuide.model_validate(dumped) == guide

    @pytest.mark.parametrize(
        "exception",
        [
            SEScheduleGuideInvalidAlwaysAllow,
            SEScheduleGuideInvalidDisplayName,
            SEScheduleGuideInvalidFolder,
            SEScheduleGuideInvalidPermissions,
            SEScheduleGuideInvalidPrompt,
            SEScheduleGuideInvalidSchedule,
            SEScheduleGuideInvalidScheduler,
            SEScheduleGuideInvalidSteps,
            SEScheduleGuideInvalidTaskName,
            SEScheduleGuideInvalidTool,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidScheduleGuideException)
        assert issubclass(SEInvalidScheduleGuideException, SEInvalidModelException)
