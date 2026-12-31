from __future__ import annotations

# Standard library imports
import json
import logging

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable
from tests.extension.adapter.ai.output.limited_reader import LimitedOutputReader
from tests.extension.adapter.ai.output.stand_in_reader import StandInOutputReader


class TestAgentOutputReaderRateLimit:
    @pytest.mark.parametrize(
        "stdout",
        [
            "429 Too Many Requests",
            json.dumps({"result": "Rate limit reached, try again later."}),
            json.dumps({"error": {"status": 429}}),
        ],
    )
    def test_a_rate_limit_answer_on_the_standard_output_is_marked(self, stdout: str) -> None:
        output = LimitedOutputReader().read(stdout, "", 0)

        assert output.rate_limited is True
        assert output.text == ""
        assert output.result is None
        assert output.tokens is None
        assert output.cost_usd is None
        assert output.tool_calls is None
        assert output.refusals is None

    @pytest.mark.parametrize("stderr", ["HTTP 429", "Error: RATE LIMIT REACHED"])
    def test_a_rate_limit_answer_on_the_error_output_of_a_failed_run_is_marked(self, stderr: str) -> None:
        output = LimitedOutputReader().read("not JSON", stderr, 1)

        assert output.rate_limited is True
        assert output.text == ""
        assert output.tokens is None

    @pytest.mark.parametrize(
        ("answer", "stderr"),
        [("Done.", ""), ("Read 4290 lines.", ""), ("Done.", "A warning about the rate of change.")],
    )
    def test_a_normal_answer_is_not_marked_and_its_text_is_read(self, answer: str, stderr: str) -> None:
        output = LimitedOutputReader().read(json.dumps({"result": answer}), stderr, 0)

        assert output.rate_limited is False
        assert output.text == answer

    def test_a_normal_answer_of_a_failed_run_is_still_unreadable(self) -> None:
        with pytest.raises(SEAdapterOutputUnreadable):
            LimitedOutputReader().read(json.dumps({"result": "Done."}), "Something failed.", 1)

    @pytest.mark.parametrize(("reader", "tells"), [(LimitedOutputReader, True), (StandInOutputReader, False)])
    def test_a_reader_tells_a_rate_limit_answer_only_when_it_has_a_pattern(self, reader: type, tells: bool) -> None:
        assert reader().tells_rate_limit() is tells

    def test_a_reader_with_no_pattern_never_marks_an_output(self) -> None:
        output = StandInOutputReader().read(json.dumps({"result": "429 rate limit reached"}), "HTTP 429", 0)

        assert output.rate_limited is False
        assert output.text == "429 rate limit reached"

    def test_the_mark_is_logged_as_a_warning_that_quotes_no_output(self, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)

        LimitedOutputReader().read("429 sk-secret-on-stdout", "sk-secret-on-stderr", 1)

        warnings = [record for record in caplog.records if record.levelno == logging.WARNING]
        assert [record.getMessage() for record in warnings] == ["Limited tool answered with a rate limit."]
        assert "sk-secret" not in caplog.text
