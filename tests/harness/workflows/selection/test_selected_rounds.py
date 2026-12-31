"""The first verify of a build run runs the whole suite, the later rounds only what their changes reach (TKT-6, L-210).

Every verify round ran ``checks.py`` on the whole suite, 19 to 31 minutes, about four and a half times per ticket,
while a fix round changes a few files. Rounds 2 and 3 of Verify and the verify after a review fix run
``checks.py --select``; one more full run is made before the person's code review when a selected round touched a
module imported by more than one package, or when what it ran is not known.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, cast

from pydantic import JsonValue

from tests.harness.workflows.helpers import RUN, TICKET, calls_of, gate_commands, simulate, step

PAGE_KEY = f"checks.py --ticket {TICKET} --page 0"
SELECT = f"checks.py --ticket {TICKET} --select"
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}
FAILURE: Dict[str, JsonValue] = {
    "check": "pytest",
    "file": "src/a.py",
    "detail": "FAILED src/a.py",
    "environment": False,
}
FAILED: Dict[str, JsonValue] = {"passed": False, "failures": [FAILURE]}
FINDING: Dict[str, JsonValue] = {"file": "src/a.py", "rule": "TKT-6", "change": "Fix it.", "severity": "blocking"}
CHANGES: Dict[str, JsonValue] = {
    "verdict": "changes",
    "findings": [FINDING],
    "resolved": [],
    "assumptions_accepted": [],
    "note": "Fix.",
}
APPROVE: Dict[str, JsonValue] = {
    "verdict": "approve",
    "findings": [],
    "resolved": ["src/a.py"],
    "assumptions_accepted": [],
    "note": "Fine.",
}


def selection(mode: str, wide: List[str]) -> Dict[str, JsonValue]:
    tests: List[JsonValue] = ["tests/convention", "tests/module/a"] if mode == "selected" else []
    return {"mode": mode, "reason": "r", "tests": tests, "files": [], "mypy": [], "wide": cast(JsonValue, wide)}


def page(passed: bool, mode: str, wide: List[str]) -> str:
    failures: List[JsonValue] = [] if passed else [FAILURE]
    check: Dict[str, JsonValue] = {
        "name": "pytest",
        "command": "uv run pytest",
        "exit_code": 0 if passed else 1,
        "status": "passed" if passed else "failed",
        "output": "",
        "reason": "",
        "failures": failures,
    }
    body = {"ticket": TICKET, "passed": passed, "offset": 0, "size_chars": 100, "total": 1, "next_offset": None}
    return json.dumps({**body, "checks": [check], "selection": selection(mode, wide)})


def run(
    tmp_path: Path, pages: List[str], verifier: List[Dict[str, JsonValue]], reviewer: List[Dict[str, JsonValue]]
) -> Dict[str, JsonValue]:
    commands = gate_commands()
    commands[PAGE_KEY] = cast(Dict[str, JsonValue], [step([text]) for text in pages])
    answers = {"verifier": cast(JsonValue, verifier), "reviewer": cast(JsonValue, reviewer)}
    return simulate(tmp_path, RUN, commands, answers)


def verifier_calls(ran: Dict[str, JsonValue]) -> List[Dict[str, JsonValue]]:
    return calls_of(ran, "verifier")


class TestSelectedRounds:
    def test_the_first_round_runs_the_whole_suite_and_the_next_one_the_selection(self, tmp_path: Path) -> None:
        pages = [page(False, "full", []), page(True, "selected", [])]
        ran = run(tmp_path, pages, [FAILED, PASSED], [APPROVE])
        calls = verifier_calls(ran)
        assert [call["label"] for call in calls] == ["verifier round 1", "verifier round 2"]
        assert SELECT not in str(calls[0]["prompt"])
        assert f"checks.py --ticket {TICKET} checks only its own files" in str(calls[0]["prompt"])
        assert SELECT in str(calls[1]["prompt"])
        assert any(
            "selected run of 2 test path(s): tests/convention, tests/module/a" in str(log) for log in ran["logs"]
        )  # type: ignore[union-attr]

    def test_the_verify_after_a_review_fix_runs_the_selection(self, tmp_path: Path) -> None:
        pages = [page(True, "full", []), page(True, "selected", [])]
        ran = run(tmp_path, pages, [PASSED, PASSED], [CHANGES, APPROVE])
        calls = verifier_calls(ran)
        assert [call["label"] for call in calls] == ["verifier round 1", "verifier after review 1"]
        assert SELECT not in str(calls[0]["prompt"])
        assert SELECT in str(calls[1]["prompt"])

    def test_a_selected_round_on_a_wide_module_gets_one_more_full_run_before_the_code_review(
        self, tmp_path: Path
    ) -> None:
        pages = [page(False, "full", []), page(True, "selected", ["src/hscaffold/model/a.py"]), page(True, "full", [])]
        ran = run(tmp_path, pages, [FAILED, PASSED, PASSED], [APPROVE])
        calls = verifier_calls(ran)
        assert [call["label"] for call in calls] == [
            "verifier round 1",
            "verifier round 2",
            "verifier full before code review",
        ]
        assert SELECT not in str(calls[2]["prompt"])
        assert cast(Dict[str, JsonValue], ran["result"])["done"] is True

    def test_a_full_round_of_select_that_fell_back_needs_no_more_full_run(self, tmp_path: Path) -> None:
        pages = [page(False, "full", []), page(True, "full", [])]
        ran = run(tmp_path, pages, [FAILED, PASSED], [APPROVE])
        assert [call["label"] for call in verifier_calls(ran)] == ["verifier round 1", "verifier round 2"]

    def test_a_failed_full_run_before_the_code_review_holds_the_push(self, tmp_path: Path) -> None:
        pages = [page(False, "full", []), page(True, "selected", ["src/hscaffold/model/a.py"]), page(False, "full", [])]
        ran = run(tmp_path, pages, [FAILED, PASSED, FAILED], [APPROVE])
        assert [call["label"] for call in verifier_calls(ran)][-1] == "verifier full before code review"
        result = cast(Dict[str, JsonValue], ran["result"])
        assert result["done"] is False
        assert "Awaiting code review" not in json.dumps(result)
