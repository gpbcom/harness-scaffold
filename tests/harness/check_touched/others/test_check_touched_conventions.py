"""A convention failure only in the files of other tasks or other open tickets is theirs, not the worker's (L-152).

On T5.31 (2026-12-22) the stop hook refused workers K09 and K10, their own files passing, because ``tests/convention``
failed on ``tests/module/qa/verdict/rerun/test_rerun.py``: a file of T8.05, another open ticket, integrated uncommitted
in the shared main checkout and copied into their worktrees. They rightly left it alone and reported it in
``blocked_by``, and T5.31's run stopped for a plan change it did not need, while T8.05's own run fixes its file.
"""

from __future__ import annotations

# Standard library imports
import copy
import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.harness.check_touched.helpers import (
    catalogue_text,
    make_repo,
    real_catalogue,
    run_hook,
    start_ticket_worker,
    write,
)

PYTEST_RULE_NAME = "pytest {1}"
THEIRS = "T9.98"
THEIR_FILE = "tests/module/qa/verdict/rerun/test_rerun.py"
OTHER_TASK_FILE = "src/hscaffold/module/qa/verdict/verdict.py"
OWN_FILE = "src/hscaffold/module/ticket/plan/plan.py"
OWN_FOLDER = "src/hscaffold/module/ticket/plan"
NOBODY_S_FILE = "src/hscaffold/core/config/file.py"
CONVENTION_TEST = "tests/convention/test_repository_conventions.py"
COMMITTED = {CONVENTION_TEST: "x = 1\n", NOBODY_S_FILE: "x = 1\n"}


def convention_output(breaches: Dict[str, List[str]]) -> str:
    """Return pytest's output for failed rules of ``tests/convention``, as the hook's ``pytest`` rule prints it."""
    lines: List[str] = []
    for rule, found in breaches.items():
        lines += [
            f"______ TestRepositoryConventions.test_the_repository_breaks_no_rule[{rule}] _______",
            "[gw0] linux -- Python 3.13",
            ">       assert rule.scanner(self.ROOT).breaches() == []",
            f"E       AssertionError: assert {found!r} == []",
            "E         Full diff: (-: missing in left side, +: extra in left side)",
            "E         - []",
            "E         + [",
            *[f"E         +     {breach!r}," for breach in found],
            "E         + ]",
            "",
            f"{CONVENTION_TEST}:17: AssertionError",
        ]
    lines.append("=========================== short test summary info ============================")
    lines += [
        f"FAILED {CONVENTION_TEST}::TestRepositoryConventions::test_the_repository_breaks_no_rule[{rule}]"
        for rule in breaches
    ]
    lines.append(f"{len(breaches)} failed, 55 passed in 4.20s")
    return "\n".join(lines)


def pytest_rule(printed: str) -> Dict[str, JsonValue]:
    """Return the ``pytest`` rule of this repository's catalogue, its command printing ``printed`` and failing."""
    rules = json.loads(real_catalogue())["rules"]
    rule: Dict[str, JsonValue] = copy.deepcopy(next(r for r in rules if r["name"] == PYTEST_RULE_NAME))
    rule["run"] = [sys.executable, "-c", f"import sys\nprint({printed!r})\nsys.exit(1)"]
    return rule


def open_ticket(main: Path, ticket: str, files: Dict[str, str]) -> None:
    """Write ``files`` uncommitted in the main checkout and record them as ``ticket``'s own, as ``integrate`` does."""
    write(main, files)
    state = main / ".git" / "erp" / ticket
    state.mkdir(parents=True)
    paths = [*files, f"docs/tickets/{ticket}/"]
    (state / "state.json").write_text(json.dumps({"ticket": ticket, "paths": paths}), encoding="utf-8")


class TestCheckTouchedConventions:
    def hook(self, tmp_path: Path, breaches: Dict[str, List[str]]) -> Tuple[int, str]:
        main = make_repo(tmp_path, catalogue_text([pytest_rule(convention_output(breaches))]), COMMITTED)
        open_ticket(main, THEIRS, {THEIR_FILE: "def test_rerun() -> None:\n    pass\n"})
        worker = start_ticket_worker(main, tmp_path, {OTHER_TASK_FILE: "x = 1\n"})
        write(worker, {OWN_FILE: "def plan() -> str:\n    return 'plan'\n"})
        result = run_hook(worker)
        return result.returncode, result.stderr

    def test_a_convention_failure_only_in_another_open_ticket_s_file_does_not_send_the_worker_back(
        self, tmp_path: Path
    ) -> None:
        code, stderr = self.hook(tmp_path, {"internal-helper-names": [f"{THEIR_FILE}:12 TestRerun.run is public"]})
        assert code == 0, stderr
        assert "tests/convention fails only on files of other tasks or open tickets" in stderr
        assert f"{THEIR_FILE} ({THEIRS})" in stderr

    def test_a_convention_failure_only_in_files_of_other_tasks_and_tickets_does_not_send_the_worker_back(
        self, tmp_path: Path
    ) -> None:
        breaches = {
            "lazy-log": [f"{OTHER_TASK_FILE}:3 the log message is not lazy"],
            "one-class-per-file": [f"{THEIR_FILE} holds 2 classes"],
        }
        code, stderr = self.hook(tmp_path, breaches)
        assert code == 0, stderr
        assert f"{OTHER_TASK_FILE} (another task)" in stderr

    @pytest.mark.parametrize(
        "breaches",
        [
            {"lazy-log": [f"{OWN_FILE}:2 the log message is not lazy"]},
            {"lazy-log": [f"{THEIR_FILE}:3 the log message is not lazy", f"{OWN_FILE}:2 the log message is not lazy"]},
            {"files-per-folder": [f"{OWN_FOLDER} holds 6 Python files"]},
            {"lazy-log": [f"{NOBODY_S_FILE}:2 the log message is not lazy"]},
            {"agent-md": ["the table of AGENT.md lists a rule with no scanner"]},
        ],
        ids=["own-file", "own-and-theirs", "own-folder", "nobody-s-file", "no-file"],
    )
    def test_a_convention_failure_not_only_in_files_of_others_still_sends_the_worker_back(
        self, tmp_path: Path, breaches: Dict[str, List[str]]
    ) -> None:
        code, stderr = self.hook(tmp_path, breaches)
        assert code == 2, stderr
