"""A file no task of the plan owns that blocks a task is given to that task, which is retried once (LV-P0-02).

In P0, five runs stopped for a plan change on such a file, T0.06 and T0.07 on the README of a parent folder. The
workflow now runs ``ticket_tree.py adopt``, which gives the file to the blocked task in ``PLAN.md``, and retries the
task. Only a file ``adopt`` refuses (another task's, another open ticket's), or one given once that blocks again, still
stops the run (L-44).

A guard test no task owns (a convention test, or a test that walks the whole source tree) is never given (TKT-19): in
T3.24 the fixer K06 was given ``test_language_name.py`` and exempted its own file from it. ``adopt`` refuses it with
``guard`` true, and the run stops at once, naming the test, the ticket's file it fails on and the only two fixes.

A file given that leaves ``PLAN.md`` failing ``check_plan.py`` stops the run too, before the task's retry and before any
other verifier or reviewer round (TKT-11, TKT-19): in T3.24 a review fixer was given ``freeze_setup.py`` with no pinned
interface and no doc-writer for ``packaging/README.md``, the run ended awaiting the person's code review, and only the
push run's gate would have refused the plan.

A blocker that names no file or folder of the repository is never a guard test, and the failing test its problem names
goes back to the task that owns it (TKT-19): in T3.28 K14 named a path the Python pack's skeleton writes into a user's
project, under ``tests/convention/``, as its blocker, and the run stopped on it as a guard while K07's
``test_unchanged.py`` was the failing test.

Before the run stops on a guard test, the test runs again on the ticket's own tree (``checks.py --guard``, L-221) once
the round's fixes are integrated (TKT-19): in T7.04 K08 reported ``test_repository_conventions.py`` for the failure
K09 reported in K03's folder, K03's fix made the convention tests pass, and the run still stopped on K08's stale guard
blocker. A guard test that passes now is dropped and the task it blocked is retried once; one that still fails stops
the run as before.

A document of the ticket that no task lists (``PLAN.md``, ``TICKET.md``...) is never given (TKT-11): in T7.07 K05 named
``PLAN.md`` as its blocker, was given the approved plan, and changed another task's interface and files. ``adopt``
refuses it with ``document`` true, and the run stops for the change the person approves, naming the file and problem.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate, step

README = "src/README.md"
PROBLEM = "The README names the module this task renamed."
FAILED: Dict[str, JsonValue] = {
    "passed": False,
    "failures": [{"check": "pytest", "file": "src/a.py", "detail": "test_a fails"}],
}
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}
CODE = "pkg/code.py"
PLAN_PROBLEM = (
    f"task K02: implementer creates {CODE} but pins no interface: write the module paths, classes, signatures and "
    "exceptions in 'interface' and in its brief (LV-P0-03, TKT-3)."
)
CHANGES: Dict[str, JsonValue] = {
    "verdict": "changes",
    "findings": [{"file": "src/a.py", "rule": "TKT-29", "change": "Freeze the grammars.", "severity": "blocking"}],
    "resolved": [],
    "assumptions_accepted": [],
    "note": "One blocking finding.",
}
APPROVE: Dict[str, JsonValue] = {
    "verdict": "approve",
    "findings": [],
    "resolved": [],
    "assumptions_accepted": [],
    "note": "Fine.",
}
GUARD = "tests/extension/pack/test_language_name.py"
GUARD_PROBLEM = "test_the_engine_code_holds_no_language_name fails on src/a.py:12: python"
GUARD_FAILED: Dict[str, JsonValue] = {
    "passed": False,
    "failures": [{"check": "pytest", "file": GUARD, "detail": f"FAILED {GUARD}::TestLanguageName - src/a.py:12"}],
}


def blocked(*files: str) -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": f, "problem": PROBLEM} for f in files]}


def adopt(adopted: List[str], refused: List[str], derived: List[str]) -> Dict[str, Dict[str, JsonValue]]:
    printed = {
        "adopted": [{"task": "K02", "file": f} for f in adopted],
        "refused": [{"file": f, "owner": "T9.98", "reason": "held by the open ticket T9.98 (TKT-16)"} for f in refused],
        "derived": derived,
    }
    return gate_commands(**{"ticket_tree.py adopt": step([json.dumps(printed)])})


def guard_refused(passes_again: bool = False) -> Dict[str, Dict[str, JsonValue]]:
    reason = "a guard test that walks the whole source tree, which no task of the plan owns: never given to K02"
    printed = {
        "adopted": [],
        "refused": [{"file": GUARD, "owner": "", "reason": reason, "guard": True}],
        "derived": [],
    }
    outcome = "passes" if passes_again else "fails (exit code 1)"
    guard = {"path": GUARD, "target": GUARD, "passed": passes_again, "exit_code": 0 if passes_again else 1}
    judged = {"guards": [{**guard, "reason": f"{GUARD} {outcome} on the ticket's own tree"}], "passed": passes_again}
    return gate_commands(**{"ticket_tree.py adopt": step([json.dumps(printed)]), "--guard": step([json.dumps(judged)])})


NOT_IN_REPOSITORY = "tests/convention/fixtures/builtin-generics/src/demo/pkg/generic.py.txt"
NOT_IN_REPOSITORY_PROBLEM = (
    f"FAILED tests/a.py::test_unchanged: the skeleton writes {NOT_IN_REPOSITORY} with an old header, which the test "
    "expects unchanged."
)


def blocked_by_a_path_in_no_file() -> Dict[str, JsonValue]:
    blocker = {"file": NOT_IN_REPOSITORY, "problem": NOT_IN_REPOSITORY_PROBLEM}
    return {**DONE, "status": "blocked", "blocked_by": [blocker]}


def adopt_finds_it_absent() -> Dict[str, Dict[str, JsonValue]]:
    absent = {"adopted": [], "refused": [], "derived": [], "problems": [], "absent": [NOT_IN_REPOSITORY]}
    reason = "a convention test, which no task of the plan owns: never given to K02"
    guard = {"adopted": [], "refused": [{"file": NOT_IN_REPOSITORY, "owner": "", "reason": reason, "guard": True}]}
    return gate_commands(
        **{"--present-only": step([json.dumps(absent)]), "ticket_tree.py adopt": step([json.dumps(guard)])}
    )


PLAN = "docs/tickets/T9.99/PLAN.md"


def document_refused() -> Dict[str, Dict[str, JsonValue]]:
    reason = "PLAN.md, a document of the ticket T9.99 that no task of the plan lists: never given to K02"
    printed = {
        "adopted": [],
        "refused": [{"file": PLAN, "owner": "", "reason": reason, "guard": False, "document": True}],
        "derived": [],
    }
    return gate_commands(**{"ticket_tree.py adopt": step([json.dumps(printed)])})


def blocked_by_guard() -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": GUARD, "problem": GUARD_PROBLEM}]}


def adopt_breaking_the_plan() -> Dict[str, Dict[str, JsonValue]]:
    printed = {"adopted": [{"task": "K02", "file": CODE}], "refused": [], "derived": [], "problems": [PLAN_PROBLEM]}
    return gate_commands(**{"ticket_tree.py adopt": step([json.dumps(printed)])})


def runner_prompts(ran: Dict[str, JsonValue]) -> str:
    return "\n".join(str(c["prompt"]) for c in calls_of(ran, "runner"))


class TestAdoptedBlockers:
    def test_a_file_no_task_owns_is_given_to_the_blocked_task_which_is_retried(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, adopt([README], [], []), {"implementer": [blocked(README), DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer", "K02 implementer"]
        assert "stopped" not in ran["result"]
        prompts = runner_prompts(ran)
        assert f'ticket_tree.py adopt --ticket T9.99 --task "K02" --path "{README}"' in prompts
        assert f"{README} blocked K02 and no task owned it: given to K02, retried once (LV-P0-02)" in prompts

    def test_the_retried_task_is_told_the_file_is_its_own(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, adopt([README], [], []), {"implementer": [blocked(README), DONE]})
        assert README in str(calls_of(ran, "implementer")[1]["prompt"])

    def test_a_file_adopt_refuses_still_stops_the_run_for_a_plan_change(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, adopt([], [README], []), {"implementer": [blocked(README), DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer"]
        assert str(ran["result"]["stopped"]).startswith("Wave 2: blocked by file(s) no task of the approved plan owns")

    def test_a_derived_file_blocks_nothing_and_the_task_is_retried(self, tmp_path: Path) -> None:
        graph = "src/.graphify/graph.svg"
        ran = simulate(tmp_path, RUN, adopt([], [], [graph]), {"implementer": [blocked(graph), DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer", "K02 implementer"]
        assert "stopped" not in ran["result"]
        assert "a derived file no ticket holds" in runner_prompts(ran)

    def test_a_file_given_once_that_blocks_the_task_again_stops_the_run(self, tmp_path: Path) -> None:
        answers = {"implementer": [blocked(README), blocked(README), DONE]}
        ran = simulate(tmp_path, RUN, adopt([README], [], []), answers)
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer", "K02 implementer"]
        assert "stopped" in ran["result"]

    def test_a_fixer_blocked_by_a_file_no_task_owns_gets_it_and_is_retried_in_the_same_round(
        self, tmp_path: Path
    ) -> None:
        answers = {"implementer": [DONE, blocked(README), DONE], "verifier": [FAILED, PASSED]}
        ran = simulate(tmp_path, RUN, adopt([README], [], []), answers)
        fixes = [c for c in calls_of(ran, "implementer") if c["label"] == "K02 implementer (fix)"]
        assert len(fixes) == 2
        assert README in str(fixes[1]["prompt"])
        # The stand-in verifier's verdict names no selection, so one more full run comes before the code review (TKT-6).
        assert [c["label"] for c in calls_of(ran, "verifier")] == [
            "verifier round 1",
            "verifier round 2",
            "verifier full before code review",
        ]
        assert "blockedBy" not in ran["result"]

    def test_a_plan_the_adoption_made_wrong_stops_the_wave_with_the_change_to_approve(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, adopt_breaking_the_plan(), {"implementer": [blocked(CODE), DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer"]
        stopped = str(ran["result"]["stopped"])
        assert stopped.startswith(f"Wave 2: {CODE} given to K02 (ticket_tree.py adopt), and docs/tickets/T9.99/PLAN.md")
        assert PLAN_PROBLEM in stopped
        following = str(ran["result"]["next"])
        assert "check_plan.py T9.99 prints nothing" in following
        assert PLAN_PROBLEM in following
        assert "have the person approve the change" in following
        assert "PLAN.md now fails check_plan.py: K02 not retried" in runner_prompts(ran)

    def test_a_plan_a_review_fixer_s_adoption_made_wrong_stops_before_the_next_review(self, tmp_path: Path) -> None:
        answers = {"implementer": [DONE, blocked(CODE), DONE], "reviewer": [CHANGES, APPROVE]}
        ran = simulate(tmp_path, RUN, adopt_breaking_the_plan(), answers)
        fixes = [c for c in calls_of(ran, "implementer") if c["label"] == "K02 implementer (fix)"]
        assert len(fixes) == 1
        assert [c["label"] for c in calls_of(ran, "reviewer")] == ["reviewer round 1"]
        assert ran["result"]["awaitingReview"] is False
        assert str(ran["result"]["stopped"]).startswith(f"Review: {CODE} given to K02 (ticket_tree.py adopt)")
        assert PLAN_PROBLEM in str(ran["result"]["next"])

    def test_a_plan_the_adoption_for_a_finished_task_made_wrong_stops_the_run(self, tmp_path: Path) -> None:
        reported = {**DONE, "blocked_by": [{"file": CODE, "problem": PROBLEM}]}
        ran = simulate(tmp_path, RUN, adopt_breaking_the_plan(), {"implementer": [reported, DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer"]
        assert str(ran["result"]["stopped"]).startswith(f"Wave 2: {CODE} given to K02 (ticket_tree.py adopt)")

    def test_a_guard_test_adopt_refuses_stops_the_wave_and_names_the_ticket_s_file(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, guard_refused(), {"implementer": [blocked_by_guard(), DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer"]
        stopped = str(ran["result"]["stopped"])
        assert stopped.startswith("Wave 2: guard test(s) fail on the ticket's own files, never handed to a fixer")
        assert f"{GUARD} fails on src/a.py, which K02 reported" in stopped
        following = str(ran["result"]["next"])
        assert (
            "never fixed by exempting a file from it, by changing it, or by hiding the names it looks for" in following
        )
        assert "a design change of the ticket's own code" in following
        assert "approved by the person" in following
        assert "is a guard test that fails on the code of K02" in runner_prompts(ran)

    def test_a_guard_test_still_failing_after_the_round_s_fixes_is_run_again_before_the_stop(
        self, tmp_path: Path
    ) -> None:
        ran = simulate(tmp_path, RUN, guard_refused(), {"implementer": [blocked_by_guard(), DONE]})
        assert f'checks.py --ticket T9.99 --guard "{GUARD}"' in runner_prompts(ran)
        assert str(ran["result"]["stopped"]).startswith("Wave 2: guard test(s) fail on the ticket's own files")

    def test_a_guard_test_that_passes_after_the_round_s_fixes_no_longer_stops_the_wave(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, guard_refused(passes_again=True), {"implementer": [blocked_by_guard(), DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer", "K02 implementer"]
        assert "stopped" not in ran["result"]
        prompts = runner_prompts(ran)
        assert f'checks.py --ticket T9.99 --guard "{GUARD}"' in prompts
        assert f"the guard test {GUARD} passes after the round" in prompts
        assert "own tree: its blocker is dropped, K02 retried once (TKT-19)" in prompts

    def test_a_guard_test_a_finished_task_reported_that_passes_again_stops_nothing(self, tmp_path: Path) -> None:
        reported = {**DONE, "blocked_by": [{"file": GUARD, "problem": GUARD_PROBLEM}]}
        ran = simulate(tmp_path, RUN, guard_refused(passes_again=True), {"implementer": [reported, DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer"]
        assert "stopped" not in ran["result"]

    def test_a_fixer_blocked_by_a_guard_test_stops_the_run_without_a_retry_or_another_round(
        self, tmp_path: Path
    ) -> None:
        answers = {"implementer": [DONE, blocked_by_guard(), DONE], "verifier": [GUARD_FAILED, PASSED]}
        ran = simulate(tmp_path, RUN, guard_refused(), answers)
        fixes = [c for c in calls_of(ran, "implementer") if c["label"] == "K02 implementer (fix)"]
        assert len(fixes) == 1
        assert [c["label"] for c in calls_of(ran, "verifier")] == ["verifier round 1"]
        assert str(ran["result"]["stopped"]).startswith("Verify: guard test(s) fail on the ticket's own files")
        assert "a design change of the ticket's own code" in str(ran["result"]["next"])

    def test_a_guard_test_a_finished_task_reports_stops_the_run(self, tmp_path: Path) -> None:
        reported = {**DONE, "blocked_by": [{"file": GUARD, "problem": GUARD_PROBLEM}]}
        ran = simulate(tmp_path, RUN, guard_refused(), {"implementer": [reported, DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer"]
        assert str(ran["result"]["stopped"]).startswith("Wave 2: guard test(s) fail on the ticket's own files")

    def test_a_path_in_no_file_of_the_repository_sends_the_failing_test_to_its_owner(self, tmp_path: Path) -> None:
        answers = {"implementer": [blocked_by_a_path_in_no_file(), DONE]}
        ran = simulate(tmp_path, RUN, adopt_finds_it_absent(), answers)
        assert "stopped" not in ran["result"]
        labels = [str(c["label"]) for c in ran["calls"] if isinstance(c, dict) and c.get("agentType") != "runner"]
        fix = labels.index("K01 test-writer (fix)")
        retry = [i for i, label in enumerate(labels) if label == "K02 implementer"]
        assert len(retry) == 2
        assert retry[0] < fix < retry[1]
        assert NOT_IN_REPOSITORY_PROBLEM in str(calls_of(ran, "test-writer")[-1]["prompt"])
        prompts = runner_prompts(ran)
        assert f'--path "{NOT_IN_REPOSITORY}" --present-only' in prompts
        assert f"{NOT_IN_REPOSITORY} blocks K02 but names no file of the repository" in prompts

    def test_a_fixer_blocked_by_a_path_in_no_file_gets_the_test_fixed_and_is_retried(self, tmp_path: Path) -> None:
        answers = {"implementer": [DONE, blocked_by_a_path_in_no_file(), DONE], "verifier": [FAILED, PASSED]}
        ran = simulate(tmp_path, RUN, adopt_finds_it_absent(), answers)
        fixes = [c for c in calls_of(ran, "implementer") if c["label"] == "K02 implementer (fix)"]
        assert len(fixes) == 2
        assert "K01 test-writer (fix)" in [c["label"] for c in calls_of(ran, "test-writer")]
        assert "blockedBy" not in ran["result"]
        assert "stopped" not in ran["result"]

    def test_a_path_in_no_file_a_finished_task_reports_reaches_the_test_s_owner(self, tmp_path: Path) -> None:
        reported = {**DONE, "blocked_by": [{"file": NOT_IN_REPOSITORY, "problem": NOT_IN_REPOSITORY_PROBLEM}]}
        ran = simulate(tmp_path, RUN, adopt_finds_it_absent(), {"implementer": [reported, DONE]})
        assert "stopped" not in ran["result"]
        assert "K01 test-writer (fix)" in [c["label"] for c in calls_of(ran, "test-writer")]

    def test_a_document_of_the_ticket_adopt_refuses_stops_the_wave(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, document_refused(), {"implementer": [blocked(PLAN), DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer"]
        stopped = str(ran["result"]["stopped"])
        assert stopped.startswith("Wave 2: the ticket's own document(s) blocked a task, never given to it")
        assert f"{PLAN} blocks K02 ({PROBLEM})" in stopped
        following = str(ran["result"]["next"])
        assert f"{PLAN} is a document of the ticket" in following
        assert "show the person the change K02 reported" in following
        assert "No task of the approved plan owns" not in following
        assert "a document of the ticket never given to a task: K02 not retried" in runner_prompts(ran)
