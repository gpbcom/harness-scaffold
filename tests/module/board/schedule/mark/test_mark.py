from __future__ import annotations

import logging
from typing import Dict, List

import pytest

from hscaffold.module.board.schedule.mark.mark import ScheduledMark


class TestScheduledMark:
    @pytest.mark.parametrize("value", ["1", " 1 ", "0", "false", "yes"])
    def test_any_value_that_is_not_blank_sets_the_mark(self, value: str) -> None:
        assert ScheduledMark(environment={"HSCAFFOLD_SCHEDULED": value}).is_set()

    @pytest.mark.parametrize(
        "environment",
        [{}, {"HSCAFFOLD_SCHEDULED": ""}, {"HSCAFFOLD_SCHEDULED": "   "}, {"HSCAFFOLD_SCHEDULED": "\t\n"}],
    )
    def test_an_absent_or_blank_variable_does_not_set_the_mark(self, environment: Dict[str, str]) -> None:
        assert not ScheduledMark(environment=environment).is_set()

    @pytest.mark.parametrize(
        "words",
        [
            ["HSCAFFOLD_SCHEDULED=1", "hscaffold", "board", "babysit"],
            ["FOO=bar", "HSCAFFOLD_SCHEDULED=1", "hscaffold"],
            ["HSCAFFOLD_SCHEDULED=0", "hscaffold"],
        ],
    )
    def test_a_leading_setting_marks_the_command(self, words: List[str]) -> None:
        assert ScheduledMark(environment={}).in_command(words)

    @pytest.mark.parametrize(
        "words",
        [
            ["hscaffold", "HSCAFFOLD_SCHEDULED=1"],
            ["FOO=bar", "hscaffold", "HSCAFFOLD_SCHEDULED=1"],
            ["HSCAFFOLD_SCHEDULED=", "hscaffold"],
            ["HSCAFFOLD_SCHEDULED=  ", "hscaffold"],
            ["hscaffold", "board", "babysit"],
            ["FOO=bar", "hscaffold"],
            [],
        ],
    )
    def test_a_command_without_a_leading_setting_is_not_marked(self, words: List[str]) -> None:
        assert not ScheduledMark(environment={}).in_command(words)

    def test_apply_under_the_mark_writes_the_agent_mark(self) -> None:
        target: Dict[str, str] = {}
        assert ScheduledMark(environment={"HSCAFFOLD_SCHEDULED": "1"}).apply(target)
        assert target == {"HSCAFFOLD_AGENT": "scheduled"}

    def test_apply_replaces_an_empty_agent_mark(self) -> None:
        target = {"HSCAFFOLD_AGENT": ""}
        assert ScheduledMark(environment={"HSCAFFOLD_SCHEDULED": "1"}).apply(target)
        assert target == {"HSCAFFOLD_AGENT": "scheduled"}

    def test_apply_keeps_an_agent_mark_already_set(self) -> None:
        target = {"HSCAFFOLD_AGENT": "claude-code"}
        assert ScheduledMark(environment={"HSCAFFOLD_SCHEDULED": "1"}).apply(target)
        assert target == {"HSCAFFOLD_AGENT": "claude-code"}

    def test_apply_under_the_mark_is_logged_at_info(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.INFO):
            ScheduledMark(environment={"HSCAFFOLD_SCHEDULED": "1"}).apply({})
        assert any(record.levelno == logging.INFO for record in caplog.records)

    @pytest.mark.parametrize("environment", [{}, {"HSCAFFOLD_SCHEDULED": " "}])
    def test_apply_without_the_mark_changes_nothing(self, environment: Dict[str, str]) -> None:
        target = {"OTHER": "value"}
        assert not ScheduledMark(environment=environment).apply(target)
        assert target == {"OTHER": "value"}
