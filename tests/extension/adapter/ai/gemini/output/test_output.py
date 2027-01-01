from __future__ import annotations

import json
import logging
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.extension.adapter.ai.gemini.output.output import GeminiOutputReader
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput

SECRET = "SECRET-TOKEN-9431"


def _stats(total: JsonValue) -> Dict[str, JsonValue]:
    return {"models": {"gemini-2.5-pro": {"tokens": {"prompt": 10, "candidates": 5, "total": total}}}}


def _stdout(**fields: JsonValue) -> str:
    return json.dumps(fields)


class TestGeminiOutputReader:
    def test_a_valid_output_gives_the_text_and_the_tokens(self) -> None:
        stdout = _stdout(response="Done.", stats=_stats(15))
        output = GeminiOutputReader().read(stdout, "", 0)
        assert output == AgentOutput(text="Done.", result=None, tokens=[CountEntry(key="gemini-2.5-pro", count=15)])

    def test_a_response_that_is_a_json_object_gives_the_result(self) -> None:
        stdout = _stdout(response='{"verdict": "approved"}')
        assert GeminiOutputReader().read(stdout, "", 0).model_dump()["result"] == {"verdict": "approved"}

    def test_a_response_that_is_not_an_object_gives_no_result(self) -> None:
        assert GeminiOutputReader().read(_stdout(response="[1, 2]"), "", 0).result is None

    def test_an_output_without_stats_gives_no_tokens(self) -> None:
        assert GeminiOutputReader().read(_stdout(response="Done."), "", 0).tokens is None

    @pytest.mark.parametrize(
        ("total", "expected"),
        [(15, {"gemini-2.5-pro": 15}), (True, None), ("15", None), (None, None)],
        ids=["int", "bool", "string", "null"],
    )
    def test_only_an_int_total_is_counted(self, total: JsonValue, expected: Optional[Dict[str, int]]) -> None:
        stdout = _stdout(response="Done.", stats=_stats(total))
        assert GeminiOutputReader().read(stdout, "", 0).model_dump()["tokens"] == expected

    def test_every_model_with_a_total_is_counted(self) -> None:
        models: Dict[str, JsonValue] = {
            "a": {"tokens": {"total": 1}},
            "b": {"tokens": {"total": True}},
            "c": {"tokens": {"total": 3}},
        }
        stdout = _stdout(response="Done.", stats={"models": models})
        assert GeminiOutputReader().read(stdout, "", 0).model_dump()["tokens"] == {"a": 1, "c": 3}

    @pytest.mark.parametrize(
        ("stdout", "exit_code"),
        [
            (_stdout(response="Done."), 1),
            ("this is not json " + SECRET, 0),
            (json.dumps([SECRET]), 0),
            (_stdout(response="Done.", error={"message": SECRET}), 0),
            (_stdout(stats=_stats(1), note=SECRET), 0),
            (_stdout(response=["x", SECRET]), 0),
            (_stdout(response=7), 0),
        ],
        ids=["exit-code", "not-json", "array", "error", "no-response", "list-response", "int-response"],
    )
    def test_unreadable_output_is_refused_and_logged(
        self, stdout: str, exit_code: int, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.ERROR), pytest.raises(SEAdapterOutputUnreadable) as raised:
            GeminiOutputReader().read(stdout, "", exit_code)
        assert raised.value.adapter_id == "gemini"
        assert SECRET not in str(raised.value)
        errors: List[logging.LogRecord] = [r for r in caplog.records if r.levelno == logging.ERROR]
        assert errors
        assert all(SECRET not in record.getMessage() for record in caplog.records)

    def test_a_null_error_is_not_an_error(self) -> None:
        assert GeminiOutputReader().read(_stdout(response="Done.", error=None), "", 0).text == "Done."

    def test_a_failed_exit_code_never_quotes_stderr(self) -> None:
        with pytest.raises(SEAdapterOutputUnreadable) as raised:
            GeminiOutputReader().read(_stdout(response="Done."), SECRET, 2)
        assert SECRET not in str(raised.value)
