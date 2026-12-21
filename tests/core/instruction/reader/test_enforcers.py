from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from tests.core.instruction.reader.stand_in_reader import StandInReader


class TestEnforcers:
    @pytest.mark.parametrize(
        "span",
        [
            "scripts/check.py",
            ".claude/hooks/format.py",
            "tools/lint.sh",
            "tests",
            "tests/",
            "tests/unit",
            ".github/workflows/ci.yml",
            ".gitlab-ci.yml",
            ".husky/pre-commit",
            ".pre-commit-config.yaml",
        ],
    )
    def test_a_script_test_hook_or_ci_file_in_backticks_is_an_enforcer(self, span: str) -> None:
        assert StandInReader().enforcers(f"Checked by `{span}` always.") == [span]

    @pytest.mark.parametrize("span", ["ruff", "uv run pytest", "120", "CLAUDE.md", "src/app.py"])
    def test_other_code_spans_are_no_enforcer(self, span: str) -> None:
        assert StandInReader().enforcers(f"Run `{span}` now.") == []

    def test_a_path_without_backticks_is_no_enforcer(self) -> None:
        assert StandInReader().enforcers("Checked by scripts/check.py and tests/.") == []

    def test_the_order_is_kept_and_each_enforcer_appears_once(self) -> None:
        text = "`tests/` then `scripts/check.py`, `tests/` again and `.gitlab-ci.yml`."
        assert StandInReader().enforcers(text) == ["tests/", "scripts/check.py", ".gitlab-ci.yml"]
