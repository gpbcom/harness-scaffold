from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from bootstrap_harness.checks.failures.environment_failures import EnvironmentFailures


class TestChecksEnvironment:
    def test_a_module_of_the_main_checkout_missing_from_the_clean_tree_is_not_the_environment(
        self, tmp_path: Path
    ) -> None:
        main, tree = tmp_path / "main", tmp_path / "tree"
        (main / "backend/sales/src/erp_sales").mkdir(parents=True)
        (main / "backend/sales/Dockerfile").write_text("", encoding="utf-8")
        tree.mkdir()
        out = "ModuleNotFoundError: No module named 'erp_sales'"
        assert EnvironmentFailures(main).environment_failure(1, out, tree) is False

    def test_a_third_party_module_missing_everywhere_is_the_environment(self, tmp_path: Path) -> None:
        out = "ModuleNotFoundError: No module named 'no_such_third_party_module'"
        assert EnvironmentFailures().environment_failure(1, out, tmp_path) is True

    def test_a_missing_command_is_the_environment(self, tmp_path: Path) -> None:
        assert EnvironmentFailures().environment_failure(127, "", tmp_path) is True

    def test_a_tool_uv_cannot_spawn_is_the_environment(self, tmp_path: Path) -> None:
        out = "error: Failed to spawn: `mkdocs`\n  cause: No such file or directory (os error 2)"
        assert EnvironmentFailures().environment_failure(2, out, tmp_path) is True
