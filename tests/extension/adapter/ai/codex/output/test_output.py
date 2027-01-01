from __future__ import annotations

import json
import logging
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.extension.adapter.ai.codex.output.output import CodexOutputReader
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput

SECRET = "SECRET-TOKEN-9431"


def _lines(*events: JsonValue) -> str:
    return "\n".join(json.dumps(event) for event in events) + "\n"


def _message(text: str) -> Dict[str, JsonValue]:
    return {"type": "item.completed", "item": {"type": "agent_message", "text": text}}


def _turn(**usage: JsonValue) -> Dict[str, JsonValue]:
    return {"type": "turn.completed", "usage": usage}


class TestCodexOutputReader:
    def test_three_lines_give_the_text_and_the_tokens(self) -> None:
        stdout = _lines(
            {"type": "thread.started", "thread_id": "t"},
            _message("Done."),
            _turn(input_tokens=10, cached_input_tokens=4, output_tokens=5),
        )
        output = CodexOutputReader().read(stdout, "", 0)
        assert output == AgentOutput(text="Done.", result=None, tokens=[CountEntry(key="codex", count=15)])

    def test_the_last_agent_message_is_the_text(self) -> None:
        stdout = _lines(_message("First."), _message("Second."), _turn(input_tokens=1, output_tokens=1))
        assert CodexOutputReader().read(stdout, "", 0).text == "Second."

    def test_blank_lines_and_unknown_events_are_ignored(self) -> None:
        stdout = (
            "\n   \n" + json.dumps({"type": "mystery.event", "x": 1}) + "\n\n" + json.dumps(_message("Hi.")) + "\n\n"
        )
        assert CodexOutputReader().read(stdout, "", 0).text == "Hi."

    def test_a_json_object_message_gives_the_result(self) -> None:
        stdout = _lines(_message(' {"verdict": "ok", "count": 2} '))
        assert CodexOutputReader().read(stdout, "", 0).model_dump()["result"] == {"verdict": "ok", "count": 2}

    def test_a_message_that_is_not_an_object_gives_no_result(self) -> None:
        assert CodexOutputReader().read(_lines(_message("[1, 2]")), "", 0).result is None

    def test_tokens_add_up_over_every_turn(self) -> None:
        stdout = _lines(_message("A."), _turn(input_tokens=1, output_tokens=2), _turn(input_tokens=3, output_tokens=4))
        assert CodexOutputReader().read(stdout, "", 0).model_dump()["tokens"] == {"codex": 10}

    def test_no_turn_completed_gives_no_tokens(self) -> None:
        assert CodexOutputReader().read(_lines(_message("A.")), "", 0).tokens is None

    @pytest.mark.parametrize(
        ("usage", "expected"),
        [
            ({"input_tokens": True, "output_tokens": 5}, {"codex": 5}),
            ({"input_tokens": 7}, {"codex": 7}),
            ({"input_tokens": "7", "output_tokens": 2}, {"codex": 2}),
            ({"input_tokens": True, "output_tokens": False}, None),
            ({}, None),
        ],
    )
    def test_a_bool_or_missing_token_count_is_left_out(
        self, usage: Dict[str, JsonValue], expected: Optional[Dict[str, int]]
    ) -> None:
        stdout = _lines(_message("A."), _turn(**usage))
        assert CodexOutputReader().read(stdout, "", 0).model_dump()["tokens"] == expected

    @pytest.mark.parametrize(
        ("stdout", "exit_code"),
        [
            (_lines(_message("Done.")), 1),
            ("this is not json " + SECRET + "\n", 0),
            (json.dumps([SECRET]) + "\n", 0),
            (_lines(_message("Done."), {"type": "turn.failed", "error": {"message": SECRET}}), 0),
            (_lines(_message("Done."), {"type": "error", "message": SECRET}), 0),
            (_lines({"type": "thread.started", "thread_id": SECRET}), 0),
            ("", 0),
        ],
        ids=["exit-code", "not-json", "array-line", "turn-failed", "error-event", "no-message", "empty"],
    )
    def test_unreadable_output_is_refused_and_logged(
        self, stdout: str, exit_code: int, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.ERROR), pytest.raises(SEAdapterOutputUnreadable) as raised:
            CodexOutputReader().read(stdout, "", exit_code)
        assert raised.value.adapter_id == "codex"
        assert SECRET not in str(raised.value)
        errors: List[logging.LogRecord] = [r for r in caplog.records if r.levelno == logging.ERROR]
        assert errors

    def test_a_failed_exit_code_never_quotes_stderr(self) -> None:
        with pytest.raises(SEAdapterOutputUnreadable) as raised:
            CodexOutputReader().read(_lines(_message("Done.")), SECRET, 2)
        assert SECRET not in str(raised.value)
