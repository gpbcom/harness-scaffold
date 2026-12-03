from __future__ import annotations

from pathlib import Path
from typing import Tuple

import pytest

from tests.harness.plan_paths.helpers import TICKET, a_task, make_tree, run_check, write_plan


class TestCheckPlanPathsCommand:
    def test_a_plan_with_real_paths_prints_nothing_and_exits_0(self, tmp_path: Path) -> None:
        write_plan(make_tree(tmp_path), [a_task("K02", "Extend backend/devops/src/erp_devops/api/app_factory.py.")])
        result = run_check(tmp_path)
        assert (result.returncode, result.stdout, result.stderr) == (0, "", "")

    def test_a_missing_plan_is_one_problem(self, tmp_path: Path) -> None:
        result = run_check(make_tree(tmp_path))
        assert result.returncode == 1
        assert result.stdout == f"docs/tickets/{TICKET}/PLAN.md: file not found: 'PLAN.md'.\n"

    def test_many_stale_paths_are_counted_past_the_limit(self, tmp_path: Path) -> None:
        tasks = [a_task(f"K{n:02d}", f"Read backend/gone/module_{n:02d}.py.") for n in range(1, 41)]
        write_plan(make_tree(tmp_path), tasks)
        lines = run_check(tmp_path).stdout.splitlines()
        assert len(lines) == 31
        assert lines[-1] == f"docs/tickets/{TICKET}/PLAN.md: and 10 more stale paths."

    @pytest.mark.parametrize("args", [(), ("T1",), (TICKET, "--root"), (TICKET, "--other")])
    def test_wrong_arguments_exit_2(self, tmp_path: Path, args: Tuple[str, ...]) -> None:
        result = run_check(tmp_path, *args) if args else run_check(tmp_path, "--root", str(tmp_path))
        assert result.returncode == 2
        assert result.stdout == ""
        assert "usage: check_plan_paths.py" in result.stderr
