from __future__ import annotations

import logging
from io import StringIO
from pathlib import Path
from typing import Callable

import pytest

from hscaffold.module.board.schedule.catalog.catalog import BoardScheduleCatalogSection
from hscaffold.module.board.schedule.exception import SEScheduleCloudRefusedError
from hscaffold.module.board.schedule.schedule import BoardSchedule
from tests.module.board.schedule.schedule.helpers import (
    SAMPLE_REASON,
    a_catalog,
    a_console,
    the_adapters,
    the_tree,
)


class TestCloudRefusal:
    @pytest.mark.parametrize(
        "ask",
        [lambda schedule: schedule.show(cloud=True), lambda schedule: schedule.refuse_cloud()],
        ids=["show", "refuse-cloud"],
    )
    def test_a_cloud_task_is_refused_with_the_reason_and_the_lack(
        self, tmp_path: Path, ask: Callable[[BoardSchedule], None], caplog: pytest.LogCaptureFixture
    ) -> None:
        out = StringIO()
        schedule = BoardSchedule(tmp_path, adapters=the_adapters(), console=a_console(out))

        with pytest.raises(SEScheduleCloudRefusedError) as raised:
            ask(schedule)

        message = str(raised.value)
        assert BoardScheduleCatalogSection().read().cloud_reason in message
        assert "scheduled-run" in message
        assert out.getvalue() == ""
        assert the_tree(tmp_path) == []
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    def test_the_reason_is_the_one_of_the_given_catalogue(self, tmp_path: Path) -> None:
        schedule = BoardSchedule(tmp_path, adapters=the_adapters(), catalog=a_catalog(["sample-tool status"]))

        with pytest.raises(SEScheduleCloudRefusedError) as raised:
            schedule.refuse_cloud()

        assert SAMPLE_REASON in str(raised.value)

    @pytest.mark.parametrize("word", ["fresh clone", "credentials", "installed"])
    def test_the_shipped_reason_says_why_a_cloud_run_cannot_work(self, word: str) -> None:
        assert word in BoardScheduleCatalogSection().read().cloud_reason
