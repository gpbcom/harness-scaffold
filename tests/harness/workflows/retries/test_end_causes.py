from __future__ import annotations

import json
import subprocess
from typing import List

import pytest
from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, js_constant, js_function

FUNCTIONS = ("endCauseOf", "earlierWorkOf", "failedResult")


class TestEndCauses:
    """REQ-T06-11: the cause of an agent ending without its result, and what its retry is told."""

    def node(self, code: str) -> JsonValue:
        source = "\n".join(
            ["const ID = 'T9.99'", js_constant(RUN, "END_CAUSES")] + [js_function(RUN, name) for name in FUNCTIONS]
        )
        result = subprocess.run(
            ["node", "-e", f"{source}\nprocess.stdout.write(JSON.stringify({code}))"],
            capture_output=True,
            text=True,
            check=True,
        )
        found: JsonValue = json.loads(result.stdout)
        return found

    def test_a_reply_that_is_a_result_has_no_cause(self) -> None:
        assert self.node(f"endCauseOf({json.dumps(DONE)})") == ""

    @pytest.mark.parametrize(
        ("reply", "cause"),
        [
            ("Error: Reached maximum number of turns (80)", "turn limit"),
            ("Prompt is too long", "out of context"),
            (None, "turn limit or out of context, not told apart"),
        ],
    )
    def test_a_reply_without_a_result_is_told_by_its_cause(self, reply: JsonValue, cause: str) -> None:
        assert self.node(f"endCauseOf({json.dumps(reply)})") == cause

    def test_the_earlier_work_opens_with_the_cause_and_names_the_pending_hand_off(self) -> None:
        text = str(self.node("earlierWorkOf(null, 'turn limit')"))
        assert text.startswith("Your first attempt ended without its result (turn limit).")
        assert "erp/T9.99/pending/" in text
        assert "git apply" in text

    def test_a_string_reply_is_kept_as_notes(self) -> None:
        assert "Its notes: I wrote the tests." in str(self.node("earlierWorkOf('I wrote the tests.', 'turn limit')"))

    def test_the_notes_are_cut_at_two_thousand_characters(self) -> None:
        text = str(self.node("earlierWorkOf('a'.repeat(5000), 'turn limit')"))
        notes = text.split("Its notes: ", 1)[1]
        assert notes.startswith("a" * 2000)
        assert "a" * 2001 not in notes

    def test_a_reply_that_is_not_a_string_adds_no_notes(self) -> None:
        assert "Its notes: " not in str(self.node("earlierWorkOf(null, 'turn limit')"))

    def test_a_second_empty_reply_is_a_failed_result_naming_the_cause(self) -> None:
        found = self.node("failedResult('turn limit')")
        assert isinstance(found, dict)
        assert found["status"] == "failed"
        assert "turn limit" in str(found["note"])
        for key in ("assumptions", "decisions"):
            empty: List[JsonValue] = []
            assert found[key] == empty
