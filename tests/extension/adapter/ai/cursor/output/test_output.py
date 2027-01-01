from __future__ import annotations

import logging

import pytest

from hscaffold.extension.adapter.ai.cursor.output.output import CursorOutputReader
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput

SECRET = "SECRET-TOKEN-9431"


class TestCursorOutputReader:
    def test_plain_text_gives_the_stripped_text_only(self) -> None:
        output = CursorOutputReader().read("Done.\n", "", 0)
        assert output == AgentOutput(text="Done.", result=None, tokens=None)

    def test_one_json_object_is_the_result(self) -> None:
        output = CursorOutputReader().read('  {"verdict": "approved"}\n', "", 0)
        assert output.model_dump()["result"] == {"verdict": "approved"}
        assert output.text == '{"verdict": "approved"}'
        assert output.tokens is None

    @pytest.mark.parametrize("stdout", ["[1, 2]", "42", "not json at all"])
    def test_anything_but_a_json_object_gives_no_result(self, stdout: str) -> None:
        output = CursorOutputReader().read(stdout, "", 0)
        assert output.result is None
        assert output.text == stdout
        assert output.tokens is None

    @pytest.mark.parametrize(
        ("stdout", "exit_code"),
        [("Done.", 1), ("Done.", 2), ("Done.", -9), ("", 0), ("   \n\t\n", 0)],
    )
    def test_an_unreadable_output_is_refused_and_logged(
        self, stdout: str, exit_code: int, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG), pytest.raises(SEAdapterOutputUnreadable) as caught:
            CursorOutputReader().read(stdout, "", exit_code)
        assert caught.value.adapter_id == "cursor"
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    @pytest.mark.parametrize(("stdout", "exit_code"), [(SECRET, 1), ("", 0)])
    def test_the_message_and_the_logs_never_quote_the_output(
        self, stdout: str, exit_code: int, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG), pytest.raises(SEAdapterOutputUnreadable) as caught:
            CursorOutputReader().read(stdout, f"stderr {SECRET}", exit_code)
        assert SECRET not in str(caught.value)
        assert SECRET not in caplog.text

    def test_a_successful_read_does_not_log_the_output(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG):
            CursorOutputReader().read(f"ok {SECRET}", f"stderr {SECRET}", 0)
        assert SECRET not in caplog.text
