"""The Verify failures are routed from the verdict file, read in pages, not from the verifier's printed report.

REQ-T06-12 (criteria 2 to 4): ``checks.py --page`` prints the verdict file one page at a time, and ``ticket-run.js``
routes every failure from it. REQ-T06-10: each failure reaches the task that owns its file. D47: when the file cannot
be read, the run behaves as today, on the verifier's report.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, cast

import pytest
from pydantic import JsonValue

from tests.harness.workflows.helpers import RUN, TICKET, calls_of, gate_commands, simulate, step

PAGE_KEY = f"checks.py --ticket {TICKET} --page"
K01_FILE = "tests/a.py"
K02_FILE = "src/a.py"
WRONG_FILE = "docs/elsewhere.md"
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}
UNREADABLE_LOG = "Verify: verdict.json could not be read, the verifier's report is used (REQ-T06-12)"


def failure(file: str, check: str = "pytest") -> Dict[str, JsonValue]:
    return {"check": check, "file": file, "detail": f"FAILED {file}", "environment": False}


def check(
    name: str, status: str, failures: Optional[List[Dict[str, JsonValue]]] = None, reason: str = ""
) -> Dict[str, JsonValue]:
    return {
        "name": name,
        "command": f"run {name}",
        "exit_code": 0 if status in ("passed", "skipped") else 1,
        "status": status,
        "output": "",
        "reason": reason,
        "failures": cast(JsonValue, failures or []),
    }


def page(
    checks: List[Dict[str, JsonValue]], offset: int = 0, next_offset: Optional[int] = None, passed: bool = False
) -> Dict[str, JsonValue]:
    return {
        "ticket": TICKET,
        "passed": passed,
        "offset": offset,
        "size_chars": 100,
        "total": 200,
        "next_offset": next_offset,
        "checks": cast(JsonValue, checks),
    }


def run_pages(
    tmp_path: Path, verifier: List[Dict[str, JsonValue]], **by_offset: List[Dict[str, JsonValue]]
) -> Dict[str, JsonValue]:
    """Run the workflow; ``p0=[page of run 1, page of run 2]`` answers each run of the page command in turn."""
    commands = gate_commands()
    for name, runs in by_offset.items():
        key = f"{PAGE_KEY} {name.removeprefix('p')}"
        commands[key] = cast(Dict[str, JsonValue], [step([json.dumps(one)]) for one in runs])
    return simulate(tmp_path, RUN, commands, {"verifier": cast(JsonValue, verifier)})


def labels_of(ran: Dict[str, JsonValue]) -> List[str]:
    calls = ran["calls"]
    assert isinstance(calls, list)
    return [str(call["label"]) for call in calls if isinstance(call, dict)]


def fix_prompts(ran: Dict[str, JsonValue]) -> Dict[str, str]:
    calls = ran["calls"]
    assert isinstance(calls, list)
    found: Dict[str, str] = {}
    for call in calls:
        assert isinstance(call, dict)
        if str(call["label"]).endswith("(fix)"):
            found[str(call["label"])] = str(call["prompt"])
    return found


def logs_of(ran: Dict[str, JsonValue]) -> List[str]:
    logs = ran["logs"]
    assert isinstance(logs, list)
    return [str(entry) for entry in logs]


def runner_prompts(ran: Dict[str, JsonValue]) -> List[str]:
    return [str(call["prompt"]) for call in calls_of(ran, "runner")]


class TestVerdictPagesRouting:
    @pytest.mark.parametrize(
        "verifier_first",
        [
            {"passed": False, "failures": [failure(WRONG_FILE)]},
            {"passed": True, "failures": []},
        ],
    )
    def test_the_fixer_is_given_the_file_of_the_page_not_the_verifiers(
        self, tmp_path: Path, verifier_first: Dict[str, JsonValue]
    ) -> None:
        first = page([check("pytest", "failed", [failure(K02_FILE)])])
        again = page([check("pytest", "passed")], passed=True)
        ran = run_pages(tmp_path, [verifier_first, PASSED], p0=[first, again])
        prompts = fix_prompts(ran)
        assert sorted(prompts) == ["K02 implementer (fix)"]
        assert f'"file":"{K02_FILE}"' in prompts["K02 implementer (fix)"]
        assert WRONG_FILE not in prompts["K02 implementer (fix)"]

    def test_a_second_page_is_read_with_its_offset_and_both_pages_reach_their_owners_in_one_round(
        self, tmp_path: Path
    ) -> None:
        first = page([check("pytest", "failed", [failure(K02_FILE)])], next_offset=1)
        second = page([check("ruff", "failed", [failure(K01_FILE, "ruff")])], offset=1)
        clean = page([check("pytest", "passed")], passed=True)
        ran = run_pages(tmp_path, [PASSED, PASSED], p0=[first, clean], p1=[second])
        assert any(f"{PAGE_KEY} 1" in prompt for prompt in runner_prompts(ran))
        labels = labels_of(ran)
        assert "verdict page 0" in labels
        assert "verdict page 1" in labels
        prompts = fix_prompts(ran)
        assert sorted(prompts) == ["K01 test-writer (fix)", "K02 implementer (fix)"]
        assert f'"file":"{K01_FILE}"' in prompts["K01 test-writer (fix)"]
        assert f'"file":"{K02_FILE}"' in prompts["K02 implementer (fix)"]
        assert labels.index("verifier round 2") > max(i for i, name in enumerate(labels) if name.endswith("(fix)"))

    @pytest.mark.parametrize("status", ["failed", "timed-out"])
    def test_a_failed_or_timed_out_check_is_never_a_pass_whatever_the_page_and_the_verifier_say(
        self, tmp_path: Path, status: str
    ) -> None:
        first = page([check("pytest", status, [failure(K02_FILE)])], passed=True)
        again = page([check("pytest", "passed")], passed=True)
        ran = run_pages(tmp_path, [PASSED, PASSED], p0=[first, again])
        assert sorted(fix_prompts(ran)) == ["K02 implementer (fix)"]
        assert "verifier round 2" in labels_of(ran)

    @pytest.mark.parametrize("status", ["failed", "timed-out"])
    def test_a_failed_check_without_a_failure_stops_the_run_before_the_review(
        self, tmp_path: Path, status: str
    ) -> None:
        first = page([check("pytest", status)], passed=True)
        ran = run_pages(tmp_path, [PASSED], p0=[first])
        assert calls_of(ran, "reviewer") == []
        assert fix_prompts(ran) == {}

    def test_a_skipped_check_is_not_applicable_and_never_a_failure(self, tmp_path: Path) -> None:
        first = page(
            [check("pytest", "passed"), check("playwright", "skipped", reason="no front end")],
            passed=True,
        )
        ran = run_pages(tmp_path, [PASSED], p0=[first])
        assert fix_prompts(ran) == {}
        assert any("Verify 1 (1 not applicable)" in prompt for prompt in runner_prompts(ran))
        assert len(calls_of(ran, "reviewer")) >= 1

    def test_when_the_page_prints_nothing_the_verifiers_report_decides_and_the_log_says_so(
        self, tmp_path: Path
    ) -> None:
        report: Dict[str, JsonValue] = {"passed": False, "failures": [failure(K02_FILE)]}
        ran = simulate(tmp_path, RUN, gate_commands(), {"verifier": cast(JsonValue, [report, PASSED])})
        assert sorted(fix_prompts(ran)) == ["K02 implementer (fix)"]
        assert UNREADABLE_LOG in logs_of(ran)
        assert not [entry for entry in logs_of(ran) if entry.startswith("Verify: routed from verdict.json")]

    def test_a_verifier_that_gives_no_report_never_lets_an_old_passing_page_pass_the_ticket(
        self, tmp_path: Path
    ) -> None:
        old = page([check("pytest", "passed")], passed=True)
        ran = run_pages(tmp_path, cast(List[Dict[str, JsonValue]], [None]), p0=[old])
        assert calls_of(ran, "reviewer") == []
        assert ran.get("done") is not True

    def test_when_the_file_is_read_the_log_says_it_was_routed_from_it(self, tmp_path: Path) -> None:
        first = page([check("pytest", "failed", [failure(K02_FILE)])])
        again = page([check("pytest", "passed")], passed=True)
        ran = run_pages(tmp_path, [PASSED, PASSED], p0=[first, again])
        routed = [entry for entry in logs_of(ran) if entry.startswith("Verify: routed from verdict.json")]
        assert routed[0] == "Verify: routed from verdict.json, 1 failure(s) in 1 page(s) (REQ-T06-12)"
        assert UNREADABLE_LOG not in logs_of(ran)

    def test_the_same_pages_given_twice_give_the_same_fixer_prompts(self, tmp_path: Path) -> None:
        def once(folder: str) -> Dict[str, str]:
            where = tmp_path / folder
            where.mkdir()
            first = page([check("pytest", "failed", [failure(K02_FILE)])], next_offset=1)
            second = page([check("ruff", "failed", [failure(K01_FILE, "ruff")])], offset=1)
            clean = page([check("pytest", "passed")], passed=True)
            return fix_prompts(run_pages(where, [PASSED, PASSED], p0=[first, clean], p1=[second]))

        assert once("one") == once("two")
