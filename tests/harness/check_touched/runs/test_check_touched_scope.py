"""The stop hook checks only what the worker changed, and nothing for documentation (TKT-13).

On 2026-12-01 a doc-writer's ``.md`` under ``.claude/`` ran the whole repository suite (2,413 tests) in its worktree, as
CI's ``repository`` flag selects it, and a package change ran it too, in up to 8 worktrees at once. The verifier's
``checks.py`` stays the full gate (TKT-6).
"""

from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.harness.check_touched.helpers import (
    add_worktree,
    catalogue_text,
    make_repo,
    real_catalogue,
    run_hook,
    write,
)

WHOLE_SUITE = "pytest tests -q -n 2 -o verbosity_assertions=2"
PRESENT = ["tests/harness/checks", "tests/convention", "tests/core/config", "tests/layout"]
DOCUMENTATION = [
    ".claude/agents/doc-writer.md",
    "docs/technical/architecture/x.md",
    "src/hscaffold/core/config/README.md",
    "src/hscaffold/core/config/.graphify/graph.svg",
]


class TestCheckTouchedScope:
    def dry_run(self, tmp_path: Path, changed: List[str]) -> List[str]:
        main = make_repo(tmp_path, real_catalogue())
        worker = add_worktree(main, tmp_path)
        for folder in PRESENT:
            (worker / folder).mkdir(parents=True, exist_ok=True)
        write(worker, {relative: "x = 1\n" for relative in changed})
        return run_hook(worker, "--dry-run").stdout.splitlines()

    def test_a_documentation_only_change_runs_nothing(self, tmp_path: Path) -> None:
        rule: Dict[str, JsonValue] = {"name": "anything", "match": ".", "run": [sys.executable, "-c", "exit(1)"]}
        main = make_repo(tmp_path, catalogue_text([rule]))
        worker = add_worktree(main, tmp_path)
        write(worker, {relative: "# x\n" for relative in DOCUMENTATION})
        assert run_hook(worker, "--dry-run").stdout == ""
        result = run_hook(worker)
        assert result.returncode == 0, result.stderr

    @pytest.mark.parametrize("page", [".claude/agents/doc-writer.md", ".claude/skills/readme/SKILL.md"])
    def test_a_harness_markdown_page_lists_no_check(self, tmp_path: Path, page: str) -> None:
        assert self.dry_run(tmp_path, [page]) == []

    def test_an_engine_change_runs_its_own_tests_and_the_conventions_never_the_whole_suite(
        self, tmp_path: Path
    ) -> None:
        lines = self.dry_run(tmp_path, ["src/hscaffold/core/config/loader.py"])
        runs = [line for line in lines if line.startswith("pytest ")]
        assert any(line.endswith("pytest tests/core/config -q -n 2 -o verbosity_assertions=2") for line in runs)
        assert any(line.endswith("pytest tests/convention -q -n 2 -o verbosity_assertions=2") for line in runs)
        assert not any(line.endswith(WHOLE_SUITE) for line in runs), runs
        assert not any("tests/layout" in line for line in runs), runs

    def test_a_harness_script_change_runs_the_conventions_and_its_own_test_folder_never_the_whole_suite(
        self, tmp_path: Path
    ) -> None:
        changed = [".claude/scripts/bootstrap_harness/checks/x.py", "tests/harness/checks/test_x.py"]
        runs = [line for line in self.dry_run(tmp_path, changed) if line.startswith("pytest ")]
        assert any(line.endswith("pytest tests/convention -q -n 2 -o verbosity_assertions=2") for line in runs)
        assert any(line.endswith("pytest tests/harness/checks -q -n 2 -o verbosity_assertions=2") for line in runs)
        assert not any(line.endswith(WHOLE_SUITE) for line in runs), runs

    def test_no_pnpm_check_exists(self, tmp_path: Path) -> None:
        lines = self.dry_run(tmp_path, ["frontend/backoffice/src/main.ts", "pnpm-workspace.yaml"])
        assert not any("pnpm" in line for line in lines)
