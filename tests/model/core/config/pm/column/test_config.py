from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.pm.column.config import ProjectManagementColumnsConfig
from hscaffold.model.core.config.pm.column.exception import (
    SEInvalidProjectManagementColumnsConfigException,
    SEProjectManagementColumnsConfigInvalidBacklog,
    SEProjectManagementColumnsConfigInvalidDone,
    SEProjectManagementColumnsConfigInvalidInReview,
    SEProjectManagementColumnsConfigInvalidPlanned,
    SEProjectManagementColumnsConfigInvalidReady,
    SEProjectManagementColumnsConfigInvalidRunning,
)


class TestProjectManagementColumnsConfig:
    def test_defaults(self) -> None:
        config = ProjectManagementColumnsConfig.model_validate({})
        assert config.backlog == "Backlog"
        assert config.ready == "Ready"
        assert config.planned == "Planned"
        assert config.running == "Running"
        assert config.in_review == "In review"
        assert config.done == "Done"
        assert ProjectManagementColumnsConfig.SECTION == "project-management.columns"

    def test_full_valid_construction(self) -> None:
        config = ProjectManagementColumnsConfig.model_validate(
            {
                "backlog": "  Icebox  ",
                "ready": "To do",
                "planned": "Selected",
                "running": "Doing",
                "in-review": "  Code review  ",
                "done": "Closed",
            }
        )
        assert config.backlog == "Icebox"
        assert config.ready == "To do"
        assert config.planned == "Selected"
        assert config.running == "Doing"
        assert config.in_review == "Code review"
        assert config.done == "Closed"

    def test_two_states_may_name_the_same_column(self) -> None:
        config = ProjectManagementColumnsConfig.model_validate({"ready": "To do", "planned": "To do"})
        assert config.ready == "To do"
        assert config.planned == "To do"

    def test_none_becomes_the_default(self) -> None:
        values: Dict[str, JsonValue] = {
            "backlog": None,
            "ready": None,
            "planned": None,
            "running": None,
            "in-review": None,
            "done": None,
        }
        config = ProjectManagementColumnsConfig.model_validate(values)
        assert config == ProjectManagementColumnsConfig.model_validate({})

    @pytest.mark.parametrize("value", ["", "   ", True, 7, ["Done"]])
    @pytest.mark.parametrize(
        ("key", "exception"),
        [
            ("backlog", SEProjectManagementColumnsConfigInvalidBacklog),
            ("ready", SEProjectManagementColumnsConfigInvalidReady),
            ("planned", SEProjectManagementColumnsConfigInvalidPlanned),
            ("running", SEProjectManagementColumnsConfigInvalidRunning),
            ("in-review", SEProjectManagementColumnsConfigInvalidInReview),
            ("done", SEProjectManagementColumnsConfigInvalidDone),
        ],
    )
    def test_rejects_bad_values(
        self, key: str, exception: Type[SEInvalidProjectManagementColumnsConfigException], value: JsonValue
    ) -> None:
        with pytest.raises(exception) as error:
            ProjectManagementColumnsConfig.model_validate({key: value})
        assert error.value.cause == f"Invalid project-management.columns.{key}: {value!r}."
        assert error.value.action == "Must be a non-empty column name."

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as error:
            ProjectManagementColumnsConfig.model_validate({"review": "In review"})
        assert "project-management.columns.review" in error.value.cause

    def test_the_review_state_is_written_in_kebab_case(self) -> None:
        dumped = ProjectManagementColumnsConfig.model_validate({"in-review": "Review"}).model_dump(by_alias=True)
        assert dumped["in-review"] == "Review"
        assert "in_review" not in dumped

    def test_round_trip(self) -> None:
        config = ProjectManagementColumnsConfig.model_validate({"backlog": "Icebox", "in-review": "Review"})
        assert ProjectManagementColumnsConfig.model_validate(config.model_dump()) == config
