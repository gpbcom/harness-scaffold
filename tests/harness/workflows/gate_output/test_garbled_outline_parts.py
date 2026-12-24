from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.harness.workflows.helpers import RUN, TASKS, calls_of, gate_commands, simulate

NOT_READ = "The plan outline or the integrated tasks could not be read"


class TestGarbledOutlineParts:
    """TKT-7, L-177: a part of the outline its runner relayed so that it no longer reads as a JSON list is asked again.

    T7.05's push run stopped twice at its gate on "The plan outline or the integrated tasks could not be read", while
    ``plan.py outline --part`` printed a clean list each time: the haiku runner of part 11/11 relayed its one-task list
    without the leading ``[``, and on the next run the runner of part 6/11 added a ``"`` after the closing ``]``. One
    garbled part out of eleven stopped the whole run. Such an answer is refused like a silence, and the part's runner
    is asked again, at most ``RUNNER_ATTEMPTS`` times.
    """

    def garbled(self, line: str) -> Dict[str, JsonValue]:
        return {"exit_code": 0, "output": ["HS_STEP=outline", line, "HS_EXIT_CODE=outline:0", "HS_DONE"]}

    def outline_calls(self, ran: Dict[str, JsonValue]) -> List[Dict[str, JsonValue]]:
        return [c for c in calls_of(ran, "runner") if str(c["label"]).startswith("outline")]

    def test_a_part_relayed_without_its_opening_bracket_is_asked_again(self, tmp_path: Path) -> None:
        line = json.dumps(TASKS)[1:]
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=["shell", self.garbled(line)])
        assert [c["label"] for c in self.outline_calls(ran)] == ["outline 1/1 T9.99", "outline 1/1 T9.99"]
        assert ran["result"]["awaitingReview"] is True

    def test_a_part_relayed_with_a_stray_quote_is_asked_again(self, tmp_path: Path) -> None:
        line = json.dumps(TASKS) + '"'
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=["shell", self.garbled(line)])
        assert len(self.outline_calls(ran)) == 2
        assert ran["result"]["awaitingReview"] is True

    def test_the_retry_is_told_why_the_answer_before_it_was_refused(self, tmp_path: Path) -> None:
        line = json.dumps(TASKS)[1:]
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=["shell", self.garbled(line)])
        retry = self.outline_calls(ran)[1]
        assert "does not read as a JSON list" in str(retry["prompt"])

    def test_a_part_garbled_at_every_attempt_still_stops_the_run_before_any_wave(self, tmp_path: Path) -> None:
        bad = self.garbled(json.dumps(TASKS)[1:])
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=["shell", bad, bad, bad])
        assert len(self.outline_calls(ran)) == 3
        assert ran["result"]["stopped"] == NOT_READ
        assert calls_of(ran, "test-writer") == []
