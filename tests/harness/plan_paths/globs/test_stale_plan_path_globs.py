from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from tests.harness.plan_paths.helpers import TICKET, a_task, make_tree, run_check, write_plan

PREFIX = f"docs/tickets/{TICKET}/PLAN.md: "
BRACE = "backend/devops/src/erp_devops/api/v1/{runs,audit}/router.py"
GLOB = "backend/devops/src/erp_devops/api/**/*.py"


def problems(root: Path) -> List[str]:
    return run_check(root).stdout.splitlines()


class TestStalePlanPathGlobs:
    def test_a_path_a_brace_entry_expands_to_is_not_stale(self, tmp_path: Path) -> None:
        expanded = "backend/devops/src/erp_devops/api/v1/runs/router.py"
        task = a_task("K02", f"Create {expanded} with the router.", files=[BRACE])
        write_plan(make_tree(tmp_path), [task])
        assert problems(tmp_path) == []

    def test_the_other_expanded_form_of_a_brace_entry_is_not_stale_either(self, tmp_path: Path) -> None:
        expanded = "backend/devops/src/erp_devops/api/v1/audit/router.py"
        task = a_task("K02", f"Create {expanded} with the router.", files=[BRACE])
        write_plan(make_tree(tmp_path), [task])
        assert problems(tmp_path) == []

    @pytest.mark.parametrize(
        "cited",
        [
            "backend/devops/src/erp_devops/api/v2/new_router.py",
            "backend/devops/src/erp_devops/api/v1/deep/er/new_router.py",
            "backend/devops/src/erp_devops/api/new_router.py",
        ],
    )
    def test_a_new_file_below_a_double_star_glob_is_not_stale(self, tmp_path: Path, cited: str) -> None:
        task = a_task("K02", f"Create {cited} with the router.", files=[GLOB])
        write_plan(make_tree(tmp_path), [task])
        assert problems(tmp_path) == []

    def test_a_path_no_entry_covers_is_still_refused_with_the_same_message(self, tmp_path: Path) -> None:
        cited = "backend/devops/src/erp_devops/service/new_service.py"
        task = a_task("K02", f"Read {cited} first.", files=[BRACE, GLOB])
        write_plan(make_tree(tmp_path), [task])
        assert problems(tmp_path) == [
            f"{PREFIX}K02: its brief cites {cited}, which does not exist and which no task of the plan creates."
        ]

    def test_a_path_below_a_brace_entry_s_sibling_folder_is_still_refused(self, tmp_path: Path) -> None:
        cited = "backend/devops/src/erp_devops/api/v1/rights/router.py"
        task = a_task("K02", f"Read {cited} first.", files=[BRACE])
        write_plan(make_tree(tmp_path), [task])
        assert problems(tmp_path) == [
            f"{PREFIX}K02: its brief cites {cited}, which does not exist and which no task of the plan creates."
        ]

    def test_a_plan_with_no_glob_and_no_brace_keeps_today_s_verdict(self, tmp_path: Path) -> None:
        cited = "backend/devops/src/erp_devops/api/v1/runs/new_router.py"
        own = "backend/devops/src/erp_devops/api/v1/runs/"
        stale = "backend/devops/src/erp_devops/api/gone.py"
        write_plan(
            make_tree(tmp_path),
            [a_task("K02", f"Create {cited}; read {stale}.", files=[own])],
        )
        assert problems(tmp_path) == [
            f"{PREFIX}K02: its brief cites {stale}, which does not exist and which no task of the plan creates."
        ]
