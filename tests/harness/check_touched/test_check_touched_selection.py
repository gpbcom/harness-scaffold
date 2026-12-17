"""The stop hook selects the checks of the worker's change as Harness-Scaffold's CI selects them (TKT-13).

The Python tests are only the changed parts' own: the whole suite in up to 8 worktrees at once overloaded the machine,
and the verifier runs them, once.
"""

from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# First-party imports
from tests.harness.check_touched.helpers import add_worktree, make_repo, real_catalogue, run_hook, write


class TestCheckTouchedSelection:
    def dry_run(self, tmp_path: Path, committed: Dict[str, str], changed: List[str]) -> List[str]:
        tmp_path.mkdir(parents=True, exist_ok=True)
        main = make_repo(tmp_path, real_catalogue(), committed)
        worker = add_worktree(main, tmp_path)
        write(worker, {relative: "x = 1\n" for relative in changed})
        return run_hook(worker, "--dry-run").stdout.splitlines()

    def test_an_engine_change_runs_mypy_as_ci_runs_it_for_the_engine(self, tmp_path: Path) -> None:
        lines = self.dry_run(tmp_path, {}, ["src/hscaffold/core/config/loader.py"])
        expected = "mypy engine: uv run mypy src tests --exclude ^tests/(harness|ci)/"
        assert expected in lines

    def test_a_harness_change_runs_no_mypy_as_ci_s_harness_job_runs_none(self, tmp_path: Path) -> None:
        lines = self.dry_run(tmp_path, {}, [".claude/scripts/bootstrap_harness/x.py"])
        assert not any("mypy" in line for line in lines)

    def test_a_changed_harness_test_file_runs_the_tests_of_its_own_folder(self, tmp_path: Path) -> None:
        committed = {"tests/harness/checks/test_a.py": "x = 1\n", "tests/convention/test_b.py": "x = 1\n"}
        lines = self.dry_run(
            tmp_path, committed, [".claude/scripts/bootstrap_harness/x.py", "tests/harness/checks/test_x.py"]
        )
        runs = [line for line in lines if line.startswith("pytest ")]
        assert any(line.endswith("pytest tests/harness/checks -q -n 2 -o verbosity_assertions=2") for line in runs)
        assert any(line.endswith("pytest tests/convention -q -n 2 -o verbosity_assertions=2") for line in runs)

    def test_a_specification_page_selects_nothing(self, tmp_path: Path) -> None:
        assert self.dry_run(tmp_path, {}, ["docs/specs/02-functional/f06-sales/README.md"]) == []
