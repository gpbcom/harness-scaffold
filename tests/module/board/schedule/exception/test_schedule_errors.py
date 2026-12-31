from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.module.board.schedule import exception
from hscaffold.module.board.schedule.exception import (
    SEScheduleCatalogUnreadableError,
    SEScheduleCloudRefusedError,
    SEScheduleError,
    SEScheduleNoSchedulerError,
)

SUBCLASSES = [SEScheduleCatalogUnreadableError, SEScheduleCloudRefusedError, SEScheduleNoSchedulerError]


class TestScheduleErrors:
    def test_the_base_error_is_an_error(self) -> None:
        assert issubclass(SEScheduleError, SEError)

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_every_schedule_error_is_a_schedule_error(self, error_class: Type[SEScheduleError]) -> None:
        assert issubclass(error_class, SEScheduleError)

    @pytest.mark.parametrize("error_class", [SEScheduleError, *SUBCLASSES])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEScheduleError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_every_error_is_re_exported_in_a_sorted_list(self) -> None:
        names = sorted(error_class.__name__ for error_class in [SEScheduleError, *SUBCLASSES])

        assert exception.__all__ == names
