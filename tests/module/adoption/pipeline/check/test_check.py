from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.adoption.pipeline.check.check import CheckCommand


class TestCheckCommand:
    @pytest.mark.parametrize(
        ("command", "expected"),
        [
            ("ruff check .", "ruff"),
            ("uv run mypy src", "mypy"),
            ("python -m pytest -q", "pytest"),
            ("pnpm eslint .", "eslint"),
            ("npx prettier --check .", "prettier"),
            ("npm run build", "build"),
            ("echo hello", None),
        ],
    )
    def test_a_command_gives_the_tool_it_runs(self, command: str, expected: Optional[str]) -> None:
        assert CheckCommand().tool(command) == expected

    @pytest.mark.parametrize(
        ("command", "expected"),
        [
            ("poetry run black --check .", "black"),
            ("python3 -m flake8 src", "flake8"),
            ("pnpm exec vitest run", "vitest"),
            ("./node_modules/.bin/tsc --noEmit", "tsc"),
            ("cargo build --release", "build"),
            ("yarn build", "build"),
        ],
    )
    def test_runners_and_path_prefixes_are_taken_off(self, command: str, expected: Optional[str]) -> None:
        assert CheckCommand().tool(command) == expected

    def test_a_build_needs_a_builder(self) -> None:
        assert CheckCommand().tool("make build") is None

    def test_the_tools_name_at_least_the_listed_checks(self) -> None:
        listed = {"ruff", "mypy", "pytest", "eslint", "prettier", "tsc", "black", "flake8", "pylint", "isort"}
        listed |= {"jest", "vitest", "playwright", "reuse"}
        assert listed <= set(CheckCommand.TOOLS.values())
