from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from tests.harness.workflows.routing.helpers import ROUTING_CONSTANTS, ROUTING_FUNCTIONS, ROUTING_TASKS, run_js

A = "tests/harness/x/test_a.py"
C = "tests/harness/x/test_c.py"
Y = ".claude/scripts/bootstrap_harness/y"
PROBLEM = "It breaks."
TWO = f"{C} and {Y}/z.py break one-class-per-file"


def item(file: str, owner: str, problem: str = PROBLEM) -> Dict[str, str]:
    return {"file": file, "owner": owner, "problem": problem}


def outcome(
    sent: Optional[List[Dict[str, str]]] = None,
    kept: Optional[List[Dict[str, str]]] = None,
    own: Optional[List[str]] = None,
    unowned: Optional[List[str]] = None,
) -> Dict[str, JsonValue]:
    return {"sent": sent or [], "kept": kept or [], "own": own or [], "unowned": unowned or []}


NOT_IN_REPOSITORY = "tests/convention/fixtures/builtin-generics/src/demo/pkg/generic.py.txt"
NAMES_A_TEST = f"FAILED {A}::test_unchanged: the skeleton writes {NOT_IN_REPOSITORY} with an old header."
HOME = "/work/harness-scaffold"
WORKER_TREE = f"{HOME}/.claude/worktrees/wf_6c3cddeb-d77-54"


def route(tmp_path: Path, blocker: Dict[str, str], by: str, wave: int, absent: str = "", home: str = "") -> JsonValue:
    blocked = next(task for task in ROUTING_TASKS if task["id"] == by)
    known = f"notInRepository.add({json.dumps(absent)}), " if absent else ""
    known += f"globalThis.HOME = {json.dumps(home)}, " if home else ""
    expression = f"({known}routeBlocker({json.dumps(blocker)}, {json.dumps(blocked)}, {wave}))"
    return run_js(tmp_path, ROUTING_FUNCTIONS, ROUTING_CONSTANTS, ROUTING_TASKS, expression)


CASES = [
    pytest.param(A, PROBLEM, "K02", 1, outcome(sent=[item(A, "K01")]), id="a plain file"),
    pytest.param(
        "tests/harness/x/test_b.py",
        PROBLEM,
        "K02",
        1,
        outcome(sent=[item("tests/harness/x/test_b.py", "K01")]),
        id="a brace group",
    ),
    pytest.param(
        f"{Y}/deep/z.py",
        PROBLEM,
        "K04",
        2,
        outcome(sent=[item(f"{Y}/deep/z.py", "K03")]),
        id="a double star glob",
    ),
    pytest.param("pyproject.toml", PROBLEM, "K04", 2, outcome(sent=[item("pyproject.toml", "K02")]), id="a root file"),
    pytest.param(
        ".claude/scripts/bootstrap_harness/x/z.py",
        PROBLEM,
        "K01",
        0,
        outcome(kept=[item(".claude/scripts/bootstrap_harness/x/z.py", "K02")]),
        id="a folder entry whose owner has not run",
    ),
    pytest.param(
        "ruff check",
        f"{A}:3:1: F401 imported but unused",
        "K02",
        1,
        outcome(sent=[item(A, "K01", f"{A}:3:1: F401 imported but unused")]),
        id="a check naming one file",
    ),
    pytest.param(
        "tests/convention",
        TWO,
        "K04",
        2,
        outcome(sent=[item(C, "K01", TWO), item(f"{Y}/z.py", "K03", TWO)]),
        id="a check naming two files",
    ),
    pytest.param(A, PROBLEM, "K01", 1, outcome(own=[A]), id="a file of the blocked task"),
    pytest.param(
        ".github/workflows/x.yml",
        PROBLEM,
        "K02",
        1,
        outcome(unowned=[".github/workflows/x.yml"]),
        id="a file no task owns",
    ),
    pytest.param(
        f"['/tmp/clean/{A}:49", PROBLEM, "K02", 1, outcome(sent=[item(A, "K01")]), id="a quoted absolute path"
    ),
    pytest.param(
        "tests/harness/x/test_a",
        "fails",
        "K02",
        1,
        outcome(sent=[item("tests/harness/x/test_a", "K01", "fails")]),
        id="a Python file without its extension",
    ),
    pytest.param("uv.lock", PROBLEM, "K01", 0, outcome(kept=[item("uv.lock", "K02")]), id="a lock file not yet run"),
]


class TestRoutingCases:
    @pytest.mark.parametrize(("file", "problem", "by", "wave", "expected"), CASES)
    def test_a_blocker_goes_to_the_owner_of_its_file(
        self, tmp_path: Path, file: str, problem: str, by: str, wave: int, expected: Dict[str, JsonValue]
    ) -> None:
        assert route(tmp_path, {"file": file, "problem": problem}, by, wave) == expected

    def test_a_blocker_naming_no_path_is_unowned_under_its_normalised_name(self, tmp_path: Path) -> None:
        found = route(tmp_path, {"file": "./nothing", "problem": "It fails."}, "K02", 1)
        assert found == outcome(unowned=["nothing"])

    def test_a_path_in_no_file_of_the_repository_sends_the_test_its_problem_names_to_its_owner(
        self, tmp_path: Path
    ) -> None:
        blocker = {"file": NOT_IN_REPOSITORY, "problem": NAMES_A_TEST}
        found = route(tmp_path, blocker, "K02", 1, absent=NOT_IN_REPOSITORY)
        assert found == outcome(sent=[item(A, "K01", NAMES_A_TEST)])

    def test_a_path_adopt_has_not_found_absent_is_still_unowned(self, tmp_path: Path) -> None:
        found = route(tmp_path, {"file": NOT_IN_REPOSITORY, "problem": NAMES_A_TEST}, "K02", 1)
        assert found == outcome(unowned=[NOT_IN_REPOSITORY])

    def test_a_root_file_named_in_a_worker_worktree_is_unowned_under_its_repository_path(self, tmp_path: Path) -> None:
        found = route(tmp_path, {"file": f"{WORKER_TREE}/mkdocs.yml", "problem": PROBLEM}, "K02", 1, home=HOME)
        assert found == outcome(unowned=["mkdocs.yml"])

    def test_a_relative_path_in_a_worker_worktree_loses_its_prefix(self, tmp_path: Path) -> None:
        relative = ".claude/worktrees/wf_6c3cddeb-d77-54/pyproject.toml"
        found = route(tmp_path, {"file": relative, "problem": PROBLEM}, "K01", 2)
        assert found == outcome(sent=[item("pyproject.toml", "K02")])

    def test_an_absolute_path_under_the_home_is_its_repository_path(self, tmp_path: Path) -> None:
        found = route(tmp_path, {"file": f"{HOME}/src/hscaffold/a.py", "problem": PROBLEM}, "K02", 1, home=HOME)
        assert found == outcome(unowned=["src/hscaffold/a.py"])

    def test_an_absolute_path_in_a_worker_worktree_of_another_checkout_is_its_repository_path(
        self, tmp_path: Path
    ) -> None:
        other = "/work/main/.claude/worktrees/wf_cdc65427-b9e-12"
        found = route(tmp_path, {"file": f"{other}/src/hscaffold/a.py", "problem": PROBLEM}, "K02", 1, home=HOME)
        assert found == outcome(unowned=["src/hscaffold/a.py"])
