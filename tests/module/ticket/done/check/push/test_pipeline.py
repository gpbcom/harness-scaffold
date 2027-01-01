from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

import pytest

from tests.module.ticket.done.check.helpers import HARNESS_YAML
from tests.module.ticket.done.check.push.helpers import (
    CI_FILE,
    UNRELATED,
    a_covered_project,
    a_workflow,
    move_base,
    run_full,
    run_push,
)
from tests.module.ticket.done.check.reuse.helpers import PACK_CHECKS, mark_evidence, rewritten

NONE_RAN = dict.fromkeys(PACK_CHECKS, False)
ALL_RAN = dict.fromkeys(PACK_CHECKS, True)
OTHER_COMMAND = "echo lint"
PLAIN_HARNESS = (HARNESS_YAML % "true").replace("host: github", "host: plain")
CASES = ["plain-git", "no-ci-file", "no-test-command"]


def a_project_of(tmp_path: Path, case: str) -> Path:
    """Build a project whose pipeline does not run the whole suite on the merge, for each case."""
    root = a_covered_project(
        tmp_path,
        ci=case != "no-ci-file",
        command=OTHER_COMMAND if case == "no-test-command" else None,
        convention=False,
    )
    if case == "plain-git":
        move_base(tmp_path, root, {"harness.yaml": PLAIN_HARNESS})
    return root


class TestDoneCheckPushPipeline:
    @pytest.mark.parametrize("case", CASES)
    def test_a_moved_base_branch_runs_every_check_again(self, tmp_path: Path, case: str) -> None:
        root = a_project_of(tmp_path, case)
        run_full(root)
        marked = mark_evidence(root)
        move_base(tmp_path, root)

        report = run_push(root)

        assert not report.reused
        assert report.passed
        assert rewritten(marked) == ALL_RAN

    def test_a_test_job_removed_on_the_base_branch_runs_every_check_again(self, tmp_path: Path) -> None:
        root = a_covered_project(tmp_path, convention=False)
        run_full(root)
        marked = mark_evidence(root)
        files: Dict[str, Optional[str]] = {**UNRELATED, CI_FILE: a_workflow(OTHER_COMMAND)}
        move_base(tmp_path, root, files)

        report = run_push(root)

        assert not report.reused
        assert rewritten(marked) == ALL_RAN

    @pytest.mark.parametrize("case", CASES)
    def test_an_unchanged_base_branch_still_reuses_the_verdict(self, tmp_path: Path, case: str) -> None:
        root = a_project_of(tmp_path, case)
        run_full(root)
        marked = mark_evidence(root)

        report = run_push(root)

        assert report.reused
        assert report.passed
        assert rewritten(marked) == NONE_RAN

    def test_outside_the_push_run_a_moved_base_branch_runs_every_check_again(self, tmp_path: Path) -> None:
        root = a_covered_project(tmp_path, convention=False)
        run_full(root)
        marked = mark_evidence(root)
        move_base(tmp_path, root)

        report = run_full(root)

        assert not report.reused
        assert rewritten(marked) == ALL_RAN
