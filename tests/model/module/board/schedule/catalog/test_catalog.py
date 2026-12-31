from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.module.board.schedule.catalog.catalog import BoardScheduleCatalog
from hscaffold.model.module.board.schedule.catalog.exception import (
    SEBoardScheduleCatalogInvalidAlwaysAllow,
    SEBoardScheduleCatalogInvalidCloudReason,
    SEBoardScheduleCatalogInvalidPermissions,
    SEBoardScheduleCatalogInvalidPrompt,
    SEBoardScheduleCatalogInvalidSchedule,
    SEBoardScheduleCatalogInvalidTaskName,
    SEBoardScheduleCatalogWideAllow,
    SEInvalidBoardScheduleCatalogException,
)


class TestBoardScheduleCatalog:
    VALID: ClassVar[Dict[str, JsonValue]] = {
        "task-name": "hscaffold-babysit",
        "prompt": "Run the board-babysit skill.",
        "schedule": "hourly on weekdays",
        "permissions": ["Run the hscaffold command."],
        "always-allow": ["hscaffold board watch", "hscaffold doctor"],
        "cloud-reason": "A cloud task has no access to the project's folder.",
    }

    @pytest.mark.parametrize("key", ["task-name", "prompt", "schedule", "permissions", "always-allow", "cloud-reason"])
    def test_defaults(self, key: str) -> None:
        data = {name: value for name, value in self.VALID.items() if name != key}
        with pytest.raises((SEInvalidBoardScheduleCatalogException, ValidationError)):
            BoardScheduleCatalog.model_validate(data)

    def test_full_valid_construction(self) -> None:
        catalog = BoardScheduleCatalog.model_validate(
            {
                "task_name": "hscaffold-babysit",
                "prompt": "Run the board-babysit skill.",
                "schedule": "hourly on weekdays",
                "permissions": ["Run the hscaffold command."],
                "always_allow": ["hscaffold board watch", "hscaffold doctor"],
                "cloud_reason": "A cloud task has no access to the project's folder.",
            }
        )
        assert catalog == BoardScheduleCatalog.model_validate(self.VALID)
        assert (catalog.task_name, catalog.schedule) == ("hscaffold-babysit", "hourly on weekdays")
        assert catalog.always_allow == ["hscaffold board watch", "hscaffold doctor"]

    @pytest.mark.parametrize(
        ("key", "exception"),
        [
            ("task-name", SEBoardScheduleCatalogInvalidTaskName),
            ("prompt", SEBoardScheduleCatalogInvalidPrompt),
            ("schedule", SEBoardScheduleCatalogInvalidSchedule),
            ("permissions", SEBoardScheduleCatalogInvalidPermissions),
            ("always-allow", SEBoardScheduleCatalogInvalidAlwaysAllow),
            ("cloud-reason", SEBoardScheduleCatalogInvalidCloudReason),
        ],
    )
    def test_none_becomes_the_default(self, key: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            BoardScheduleCatalog.model_validate({**self.VALID, key: None})

    @pytest.mark.parametrize(
        ("key", "bad", "exception"),
        [
            ("task-name", "", SEBoardScheduleCatalogInvalidTaskName),
            ("task-name", "Hscaffold-Babysit", SEBoardScheduleCatalogInvalidTaskName),
            ("task-name", "hscaffold_babysit", SEBoardScheduleCatalogInvalidTaskName),
            ("task-name", "hscaffold babysit", SEBoardScheduleCatalogInvalidTaskName),
            ("task-name", True, SEBoardScheduleCatalogInvalidTaskName),
            ("prompt", "", SEBoardScheduleCatalogInvalidPrompt),
            ("prompt", "   ", SEBoardScheduleCatalogInvalidPrompt),
            ("prompt", "Run the skill.\nThen merge.", SEBoardScheduleCatalogInvalidPrompt),
            ("prompt", "Run the skill.\r\nThen merge.", SEBoardScheduleCatalogInvalidPrompt),
            ("prompt", True, SEBoardScheduleCatalogInvalidPrompt),
            ("schedule", "", SEBoardScheduleCatalogInvalidSchedule),
            ("schedule", "   ", SEBoardScheduleCatalogInvalidSchedule),
            ("schedule", True, SEBoardScheduleCatalogInvalidSchedule),
            ("permissions", [], SEBoardScheduleCatalogInvalidPermissions),
            ("permissions", [""], SEBoardScheduleCatalogInvalidPermissions),
            ("permissions", [True], SEBoardScheduleCatalogInvalidPermissions),
            ("permissions", "Run the command.", SEBoardScheduleCatalogInvalidPermissions),
            ("always-allow", [""], SEBoardScheduleCatalogInvalidAlwaysAllow),
            ("always-allow", ["   "], SEBoardScheduleCatalogInvalidAlwaysAllow),
            ("always-allow", [True], SEBoardScheduleCatalogInvalidAlwaysAllow),
            ("always-allow", "hscaffold doctor", SEBoardScheduleCatalogInvalidAlwaysAllow),
            ("always-allow", ["hscaffold"], SEBoardScheduleCatalogWideAllow),
            ("always-allow", ["hscaffold *"], SEBoardScheduleCatalogWideAllow),
            ("always-allow", ["Bash(hscaffold:*)"], SEBoardScheduleCatalogWideAllow),
            ("always-allow", ["hscaffold doctor", "hscaffold *"], SEBoardScheduleCatalogWideAllow),
            ("cloud-reason", "", SEBoardScheduleCatalogInvalidCloudReason),
            ("cloud-reason", "   ", SEBoardScheduleCatalogInvalidCloudReason),
            ("cloud-reason", True, SEBoardScheduleCatalogInvalidCloudReason),
        ],
    )
    def test_rejects_bad_values(self, key: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            BoardScheduleCatalog.model_validate({**self.VALID, key: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            BoardScheduleCatalog.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        catalog = BoardScheduleCatalog.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            catalog.schedule = "daily"

    def test_round_trip(self) -> None:
        catalog = BoardScheduleCatalog.model_validate(self.VALID)
        dumped = catalog.model_dump(mode="json")
        assert dumped == self.VALID
        assert BoardScheduleCatalog.model_validate(dumped) == catalog

    @pytest.mark.parametrize(
        "exception",
        [
            SEBoardScheduleCatalogInvalidAlwaysAllow,
            SEBoardScheduleCatalogInvalidCloudReason,
            SEBoardScheduleCatalogInvalidPermissions,
            SEBoardScheduleCatalogInvalidPrompt,
            SEBoardScheduleCatalogInvalidSchedule,
            SEBoardScheduleCatalogInvalidTaskName,
            SEBoardScheduleCatalogWideAllow,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidBoardScheduleCatalogException)
        assert issubclass(SEInvalidBoardScheduleCatalogException, SEInvalidModelException)
