from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from tests.harness.check_touched.helpers import add_worktree, make_repo, real_catalogue, run_hook

PYTEST = "uv run pytest {folder} -q -n 2 -o verbosity_assertions=2"
ENGINE_MYPY = "uv run mypy src tests --exclude ^tests/(harness|ci)/"


class TestCheckTouchedLayout:
    def dry_run(self, tmp_path: Path, created: List[str], present: List[str]) -> List[str]:
        tmp_path.mkdir(parents=True, exist_ok=True)
        main = make_repo(tmp_path, real_catalogue())
        worker = add_worktree(main, tmp_path)
        for relative in created:
            path = worker / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x = 1\n", encoding="utf-8")
        for relative in present:
            (worker / relative).mkdir(parents=True, exist_ok=True)
        return run_hook(worker, "--dry-run").stdout.splitlines()

    def test_an_engine_change_lists_ruff_mypy_and_the_mirrored_tests_and_the_conventions(self, tmp_path: Path) -> None:
        source = "src/hscaffold/core/config/loader.py"
        before = self.dry_run(tmp_path / "a", [source], [])
        assert any(line.endswith(f"uv run ruff check {source}") for line in before)
        assert any(line.endswith(f"uv run ruff format --check {source}") for line in before)
        assert any(line.endswith(ENGINE_MYPY) for line in before)
        assert not any("pytest" in line for line in before)
        after = self.dry_run(tmp_path / "b", [source], ["tests/core/config", "tests/convention", "tests/layout"])
        runs = [line for line in after if line.startswith("pytest ")]
        assert any(line.endswith(PYTEST.format(folder="tests/core/config")) for line in runs)
        assert any(line.endswith(PYTEST.format(folder="tests/convention")) for line in runs)
        assert not any("tests/layout" in line for line in runs)
        assert not any(line.endswith(PYTEST.format(folder="tests")) for line in runs)

    @pytest.mark.parametrize(
        ("source", "folder"),
        [
            ("src/hscaffold/command/spec/spec.py", "tests/command"),
            ("src/hscaffold/model/core/config/git.py", "tests/model"),
            ("src/hscaffold/core/git/process/process.py", "tests/core/git"),
            ("src/hscaffold/engine/managed/drift/drift.py", "tests/engine/managed"),
            ("src/hscaffold/extension/registry/registry.py", "tests/extension/registry"),
            ("src/hscaffold/module/spec/flow.py", "tests/module/spec"),
        ],
    )
    def test_a_folder_of_a_layer_runs_its_own_tests_and_not_those_of_the_layer(
        self, tmp_path: Path, source: str, folder: str
    ) -> None:
        lines = self.dry_run(tmp_path, [source], [folder])
        runs = [line for line in lines if line.startswith("pytest ")]
        assert len(runs) == 1
        assert runs[0].endswith(PYTEST.format(folder=folder))

    def test_an_engine_change_without_a_mirrored_test_folder_runs_only_the_conventions(self, tmp_path: Path) -> None:
        lines = self.dry_run(tmp_path, ["src/hscaffold/core/config/loader.py"], ["tests/convention"])
        runs = [line for line in lines if line.startswith("pytest ")]
        assert len(runs) == 1
        assert runs[0].endswith(PYTEST.format(folder="tests/convention"))

    @pytest.mark.parametrize(
        ("test_file", "folder"),
        [
            ("tests/core/config/test_loader.py", "tests/core/config"),
            ("tests/convention/test_layers.py", "tests/convention"),
        ],
    )
    def test_a_change_only_under_tests_lists_ruff_and_the_collection_but_no_test_run(
        self, tmp_path: Path, test_file: str, folder: str
    ) -> None:
        lines = self.dry_run(tmp_path, [test_file], [])
        assert any(line.endswith(f"uv run ruff check {test_file}") for line in lines)
        collect = f"pytest collect tests: uv run pytest --collect-only -q -p no:cacheprovider {test_file}"
        assert collect in lines
        assert not any("pytest" in line and "--collect-only" not in line for line in lines)
        assert not any("mypy" in line for line in lines)

    def test_a_harness_script_is_linted_and_runs_the_convention_tests_not_the_repository_suite(
        self, tmp_path: Path
    ) -> None:
        lines = self.dry_run(
            tmp_path, [".claude/scripts/tickets/checks.py"], ["tests/harness/checks", "tests/convention"]
        )
        assert any(line.endswith("uv run ruff check .claude/scripts/tickets/checks.py") for line in lines)
        assert not any("mypy" in line for line in lines)
        assert any(line.endswith(PYTEST.format(folder="tests/convention")) for line in lines)
        assert not any(line.endswith(PYTEST.format(folder="tests")) for line in lines)

    def test_a_ci_script_change_runs_no_mypy_as_the_harness_job_does(self, tmp_path: Path) -> None:
        lines = self.dry_run(tmp_path, [".github/scripts/bootstrap_ci/x.py"], [])
        assert not any("mypy" in line for line in lines)

    def test_a_hook_change_is_linted_but_not_type_checked(self, tmp_path: Path) -> None:
        lines = self.dry_run(tmp_path, [".claude/hooks/x.py"], [])
        assert any(line.endswith("uv run ruff check .claude/hooks/x.py") for line in lines)
        assert not any("mypy" in line for line in lines)

    @pytest.mark.parametrize("path", ["frontend/backoffice/src/a.ts", "infra/terraform/ovhcloud/main.tf"])
    def test_a_file_of_no_python_project_lists_no_check(self, tmp_path: Path, path: str) -> None:
        assert self.dry_run(tmp_path, [path], []) == []
