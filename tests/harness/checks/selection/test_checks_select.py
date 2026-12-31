"""``checks.py --select`` runs only what the files changed since the last full run reach (TKT-6, L-214).

A full run records the tree it judged and the files its failures named; a selected round lists the files changed since
that tree, adds those failed since, and runs pytest on the tests they reach. ``uv`` is a stand-in on the ``PATH`` that
logs each command it is asked to run.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.checks.pre_push.helpers import copy_checks, git, read_log, stand_in

TICKET = "T9.08"
THING = "src/hscaffold/engine/alpha/thing.py"
USER = "src/hscaffold/module/gamma/user.py"
FAILING = "tests/module/delta/test_other.py"
REFS_STUB = "import sys\nsys.exit(0)\n"
FILES: Dict[str, str] = {
    ".claude/scripts/tickets/ticket_refs.py": REFS_STUB,
    "pyproject.toml": "[project]\nname = 'sample'\n",
    THING: "VALUE = 1\n",
    USER: "from hscaffold.engine.alpha.thing import VALUE\n",
    "src/hscaffold/module/delta/other.py": "OTHER = 1\n",
    "tests/engine/alpha/test_thing.py": "from hscaffold.engine.alpha.thing import VALUE\n",
    "tests/module/gamma/test_user.py": "from hscaffold.module.gamma.user import VALUE\n",
    FAILING: "from hscaffold.module.delta.other import OTHER\n",
    "tests/convention/test_rules.py": "",
}


def a_ticket(tmp_path: Path) -> Tuple[Path, Path, Path]:
    """Return a repository whose ticket changed ``THING``, its stand-in tools folder and their log."""
    repo = tmp_path / "main"
    log = tmp_path / "tools.log"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "develop")
    copy_checks(repo, FILES)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    (repo / THING).write_text("VALUE = 2\n", encoding="utf-8")
    state = repo / ".git" / "erp" / TICKET
    state.mkdir(parents=True)
    paths = ["src/", "tests/", "pyproject.toml", f"docs/tickets/{TICKET}/"]
    (state / "state.json").write_text(json.dumps({"ticket": TICKET, "paths": paths}), encoding="utf-8")
    tools = tmp_path / "bin"
    tools.mkdir()
    stand_in(tools, "uv", log)
    return repo, tools, log


def verify(repo: Path, tools: Path, *args: str) -> JsonTypes.Object:
    env: Dict[str, str] = {**os.environ, "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"}
    result = subprocess.run(
        [sys.executable, str(repo / ".claude/scripts/tickets/checks.py"), "--ticket", TICKET, *args],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
        env=env,
        timeout=120,
    )
    verdict: JsonTypes.Object = json.loads(result.stdout.splitlines()[-1])
    return verdict


def pytest_runs(log: Path) -> List[List[str]]:
    runs = [[str(part) for part in entry["argv"]] for entry in read_log(log)]  # type: ignore[union-attr]
    return [run[: run.index("--basetemp")] for run in runs if run[2:3] == ["pytest"]]


def selection_of(verdict: JsonTypes.Object) -> Dict[str, JsonTypes.Value]:
    selection = verdict["selection"]
    assert isinstance(selection, dict), verdict
    return selection


class TestChecksSelect:
    def test_a_selected_round_runs_only_the_tests_its_changes_reach(self, tmp_path: Path) -> None:
        repo, tools, log = a_ticket(tmp_path)
        first = verify(repo, tools)
        assert first["passed"] is True, first
        assert selection_of(first)["mode"] == "full"
        assert [run[3] for run in pytest_runs(log)] == ["tests"]
        assert (repo / ".git" / "erp" / TICKET / "full-run.json").is_file()
        (repo / USER).write_text("from hscaffold.engine.alpha.thing import VALUE as V\n", encoding="utf-8")
        log.unlink()
        second = verify(repo, tools, "--select")
        assert second["passed"] is True, second
        selection = selection_of(second)
        assert selection["mode"] == "selected"
        assert selection["tests"] == ["tests/convention", "tests/module/gamma"]
        assert [run for run in pytest_runs(log) if "tests" in run] == []
        assert "tests/module/gamma" in pytest_runs(log)[0]
        assert not any("tests/engine/alpha" in run for run in pytest_runs(log))
        mypy = ["uv", "run", "mypy", USER, "tests/module/gamma/test_user.py"]
        assert mypy in [[str(part) for part in entry["argv"]] for entry in read_log(log)]  # type: ignore[union-attr]

    def test_a_selected_verdict_is_never_reused_as_a_full_one(self, tmp_path: Path) -> None:
        repo, tools, log = a_ticket(tmp_path)
        verify(repo, tools)
        (repo / USER).write_text("from hscaffold.engine.alpha.thing import VALUE as V\n", encoding="utf-8")
        second = verify(repo, tools, "--select")
        assert second["passed"] is True, second
        recorded = json.loads((repo / ".git" / "erp" / TICKET / "verified.json").read_text(encoding="utf-8"))
        assert recorded["selection"] == "full"
        written = json.loads((repo / f"docs/tickets/{TICKET}/tests-evidences/verdict.json").read_text(encoding="utf-8"))
        assert written["selection"]["mode"] == "selected"
        assert selection_of(verify(repo, tools, "--page", "0"))["mode"] == "selected"
        log.unlink()
        third = verify(repo, tools)
        assert "reused" not in third
        assert selection_of(third)["mode"] == "full"
        assert [run[3] for run in pytest_runs(log)] == ["tests"]

    def test_a_test_that_failed_in_the_full_run_runs_again_in_the_next_selected_round(self, tmp_path: Path) -> None:
        repo, tools, log = a_ticket(tmp_path)
        stand_in(tools, "uv", log, fail_on="pytest", output=f"FAILED {FAILING}::test_other - assert 0")
        first = verify(repo, tools)
        assert first["passed"] is False, first
        stand_in(tools, "uv", log)
        (repo / USER).write_text("from hscaffold.engine.alpha.thing import VALUE as V\n", encoding="utf-8")
        log.unlink()
        second = verify(repo, tools, "--select")
        assert selection_of(second)["mode"] == "selected"
        assert FAILING in pytest_runs(log)[0]

    def test_select_without_a_full_run_runs_the_whole_suite(self, tmp_path: Path) -> None:
        repo, tools, log = a_ticket(tmp_path)
        verdict = verify(repo, tools, "--select")
        selection = selection_of(verdict)
        assert selection["mode"] == "full"
        assert "no full run" in str(selection["reason"])
        assert [run[3] for run in pytest_runs(log)] == ["tests"]

    def test_a_changed_workspace_file_runs_the_whole_suite(self, tmp_path: Path) -> None:
        repo, tools, log = a_ticket(tmp_path)
        verify(repo, tools)
        (repo / "pyproject.toml").write_text("[project]\nname = 'other'\n", encoding="utf-8")
        log.unlink()
        verdict = verify(repo, tools, "--select")
        selection = selection_of(verdict)
        assert selection["mode"] == "full"
        assert "pyproject.toml" in str(selection["reason"])
        assert [run[3] for run in pytest_runs(log)] == ["tests"]
