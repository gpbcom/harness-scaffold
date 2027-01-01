from __future__ import annotations

import json
import logging
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.extension.adapter.ai.antigravity.output.output import AntigravityOutputReader
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput

SECRET = "SECRET-TOKEN-7718"


def _stdout(response: JsonValue = "Done.", stats: Optional[JsonValue] = None, **extra: JsonValue) -> str:
    payload: Dict[str, JsonValue] = {"response": response, **extra}
    if stats is not None:
        payload["stats"] = stats
    return json.dumps(payload)


def _stats(**totals: JsonValue) -> Dict[str, JsonValue]:
    return {"models": {name: {"tokens": {"total": total}} for name, total in totals.items()}}


class TestAntigravityOutputReader:
    def test_a_response_with_stats_gives_the_text_and_the_tokens(self) -> None:
        stdout = json.dumps(
            {
                "response": "Done.",
                "stats": {"models": {"gemini-2.5-pro": {"tokens": {"prompt": 10, "candidates": 5, "total": 15}}}},
            }
        )
        output = AntigravityOutputReader().read(stdout, "", 0)
        assert output == AgentOutput(text="Done.", result=None, tokens=[CountEntry(key="gemini-2.5-pro", count=15)])

    def test_a_response_that_is_a_json_object_gives_the_result(self) -> None:
        stdout = _stdout(json.dumps({"verdict": "approved"}))
        assert AntigravityOutputReader().read(stdout, "", 0).model_dump()["result"] == {"verdict": "approved"}

    def test_a_response_that_is_not_an_object_gives_no_result(self) -> None:
        assert AntigravityOutputReader().read(_stdout("[1, 2]"), "", 0).result is None

    def test_surrounding_whitespace_is_ignored(self) -> None:
        assert AntigravityOutputReader().read("\n  " + _stdout("Hi.") + "\n", "", 0).text == "Hi."

    def test_several_models_each_give_their_total(self) -> None:
        stdout = _stdout(stats=_stats(a=3, b=4))
        assert AntigravityOutputReader().read(stdout, "", 0).model_dump()["tokens"] == {"a": 3, "b": 4}

    def test_no_stats_gives_no_tokens(self) -> None:
        assert AntigravityOutputReader().read(_stdout(), "", 0).tokens is None

    @pytest.mark.parametrize(
        ("stats", "expected"),
        [
            (_stats(a=True), None),
            (_stats(a="7"), None),
            (_stats(a=None), None),
            (_stats(a=True, b=6), {"b": 6}),
            ({"models": {}}, None),
            ({"models": {"a": {"tokens": {}}}}, None),
            ({"models": {"a": {}}}, None),
            ({}, None),
        ],
        ids=["bool", "string", "null", "bool-and-int", "no-model", "no-total", "no-tokens", "no-models"],
    )
    def test_only_an_int_total_is_counted(
        self, stats: Dict[str, JsonValue], expected: Optional[Dict[str, int]]
    ) -> None:
        assert AntigravityOutputReader().read(_stdout(stats=stats), "", 0).model_dump()["tokens"] == expected

    @pytest.mark.parametrize("stdout", ["", "   ", "\n\t\n"], ids=["empty", "spaces", "newlines"])
    def test_output_lost_when_piped_is_a_failed_run(self, stdout: str, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.ERROR), pytest.raises(SEAdapterOutputUnreadable) as raised:
            AntigravityOutputReader().read(stdout, "", 0)
        assert raised.value.adapter_id == "antigravity"
        assert [r for r in caplog.records if r.levelno == logging.ERROR]

    @pytest.mark.parametrize(
        ("stdout", "exit_code"),
        [
            (_stdout("Done."), 1),
            ("this is not json " + SECRET, 0),
            (json.dumps([SECRET]), 0),
            (json.dumps(SECRET), 0),
            (_stdout("Done.", error={"message": SECRET}), 0),
            (_stdout("Done.", error=SECRET), 0),
            (json.dumps({"stats": _stats(a=1), "note": SECRET}), 0),
            (_stdout([SECRET]), 0),
            (_stdout(42), 0),
        ],
        ids=[
            "exit-code",
            "not-json",
            "array",
            "string",
            "error-object",
            "error-string",
            "no-response",
            "list-response",
            "number-response",
        ],
    )
    def test_unreadable_output_is_refused_and_logged(
        self, stdout: str, exit_code: int, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.ERROR), pytest.raises(SEAdapterOutputUnreadable) as raised:
            AntigravityOutputReader().read(stdout, "", exit_code)
        assert raised.value.adapter_id == "antigravity"
        assert SECRET not in str(raised.value)
        errors: List[logging.LogRecord] = [r for r in caplog.records if r.levelno == logging.ERROR]
        assert errors
        assert SECRET not in caplog.text

    def test_a_null_error_is_not_a_failure(self) -> None:
        assert AntigravityOutputReader().read(_stdout("Done.", error=None), "", 0).text == "Done."

    def test_a_failed_exit_code_never_quotes_stderr(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.ERROR), pytest.raises(SEAdapterOutputUnreadable) as raised:
            AntigravityOutputReader().read(_stdout("Done."), SECRET, 2)
        assert SECRET not in str(raised.value)
        assert SECRET not in caplog.text
