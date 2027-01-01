from __future__ import annotations

import json
import logging
from typing import Dict, Optional

import pytest
from pydantic import JsonValue

from hscaffold.extension.adapter.ai.opencode.output.output import OpenCodeOutputReader
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput

SECRET = "SECRET-TOKEN-9431"


def _lines(*events: JsonValue) -> str:
    return "\n".join(json.dumps(event) for event in events) + "\n"


def _start() -> Dict[str, JsonValue]:
    return {"type": "step_start", "part": {}}


def _text(text: str) -> Dict[str, JsonValue]:
    return {"type": "text", "part": {"type": "text", "text": text}}


def _finish(**tokens: JsonValue) -> Dict[str, JsonValue]:
    return {"type": "step_finish", "part": {"tokens": tokens}}


class TestOpenCodeOutputReader:
    def test_the_events_of_a_run_give_the_text_and_the_tokens(self) -> None:
        stdout = _lines(_start(), _text("Done."), _finish(input=10, output=5))
        output = OpenCodeOutputReader().read(stdout, "", 0)
        assert output == AgentOutput(text="Done.", result=None, tokens=[CountEntry(key="opencode", count=15)])

    def test_the_answer_is_the_text_of_the_last_text_event(self) -> None:
        stdout = _lines(_text("First."), _finish(input=1, output=1), _text("Second."), _finish(input=1, output=1))
        assert OpenCodeOutputReader().read(stdout, "", 0).text == "Second."

    def test_blank_lines_are_skipped(self) -> None:
        stdout = "\n   \n" + json.dumps(_start()) + "\n\n" + json.dumps(_text("Hi.")) + "\n\n"
        assert OpenCodeOutputReader().read(stdout, "", 0).text == "Hi."

    def test_a_json_object_answer_gives_the_result(self) -> None:
        stdout = _lines(_text(' {"verdict": "ok", "count": 2} '))
        assert OpenCodeOutputReader().read(stdout, "", 0).model_dump()["result"] == {"verdict": "ok", "count": 2}

    def test_an_answer_that_is_not_an_object_gives_no_result(self) -> None:
        assert OpenCodeOutputReader().read(_lines(_text("[1, 2]")), "", 0).result is None

    def test_tokens_add_up_over_every_finished_step(self) -> None:
        stdout = _lines(_text("A."), _finish(input=1, output=2), _finish(input=3, output=4))
        assert OpenCodeOutputReader().read(stdout, "", 0).model_dump()["tokens"] == {"opencode": 10}

    def test_no_finished_step_gives_no_tokens(self) -> None:
        assert OpenCodeOutputReader().read(_lines(_start(), _text("A.")), "", 0).tokens is None

    @pytest.mark.parametrize(
        ("tokens", "expected"),
        [
            ({"input": 10, "output": 5}, {"opencode": 15}),
            ({"input": True, "output": 5}, {"opencode": 5}),
            ({"input": 7}, {"opencode": 7}),
            ({"input": "7", "output": 2}, {"opencode": 2}),
            ({"input": 1.5, "output": 2}, {"opencode": 2}),
            ({"input": True, "output": False}, None),
            ({}, None),
        ],
    )
    def test_a_bool_or_non_integer_count_is_ignored(
        self, tokens: Dict[str, JsonValue], expected: Optional[Dict[str, int]]
    ) -> None:
        stdout = _lines(_text("A."), _finish(**tokens))
        assert OpenCodeOutputReader().read(stdout, "", 0).model_dump()["tokens"] == expected

    @pytest.mark.parametrize(
        ("stdout", "exit_code"),
        [
            (_lines(_text("Done.")), 1),
            ("", 0),
            ("this is not json " + SECRET + "\n", 0),
            (json.dumps([SECRET]) + "\n", 0),
            (_lines(_text("Done."), {"type": "error", "error": {"message": SECRET}}), 0),
            (_lines(_start(), _finish(input=1, output=1)), 0),
        ],
        ids=["exit-code", "empty", "not-json", "array-line", "error-event", "no-text-event"],
    )
    def test_unreadable_output_is_refused(self, stdout: str, exit_code: int) -> None:
        with pytest.raises(SEAdapterOutputUnreadable) as raised:
            OpenCodeOutputReader().read(stdout, "", exit_code)
        assert raised.value.adapter_id == "opencode"
        assert SECRET not in str(raised.value)

    @pytest.mark.parametrize(
        ("stdout", "exit_code"),
        [
            (_lines(_text(SECRET)), 2),
            ("not json " + SECRET + "\n", 0),
            (json.dumps([SECRET]) + "\n", 0),
            (_lines({"type": "error", "error": {"message": SECRET}}), 0),
            (_lines({"type": "step_start", "part": {"id": SECRET}}), 0),
        ],
        ids=["exit-code", "not-json", "array-line", "error-event", "no-text-event"],
    )
    def test_a_refused_output_is_logged_without_quoting_it(
        self, stdout: str, exit_code: int, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG), pytest.raises(SEAdapterOutputUnreadable) as raised:
            OpenCodeOutputReader().read(stdout, SECRET, exit_code)
        assert SECRET not in str(raised.value)
        assert [record for record in caplog.records if record.levelno == logging.ERROR]
        assert SECRET not in caplog.text

    def test_a_read_output_is_never_quoted_in_the_logs(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG):
            OpenCodeOutputReader().read(_lines(_text(SECRET), _finish(input=1, output=1)), SECRET, 0)
        assert caplog.records
        assert SECRET not in caplog.text
