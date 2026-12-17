from __future__ import annotations

# Standard library imports
import asyncio
import re
import shutil
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.module.rule.hook.enums import HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.format.format import FormatEditedHook
from hscaffold.module.rule.hook.set.set import HookSetFile


class TestPythonHookSet:
    CHECKS: List[Tuple[str, List[str], CostClass]] = [
        ("ruff check", ["uv", "run", "ruff", "check", "{files}"], CostClass.LIGHT),
        ("ruff format check", ["uv", "run", "ruff", "format", "--check", "{files}"], CostClass.LIGHT),
        ("mypy", ["uv", "run", "mypy", "{files}"], CostClass.HEAVY),
        ("pytest collect", ["uv", "run", "pytest", "--collect-only", "-q", "{files}"], CostClass.HEAVY),
    ]

    def test_the_set_belongs_to_the_python_pack(self) -> None:
        hook_set = HookSetFile().of_pack(PythonPack)
        assert hook_set is not None
        assert hook_set.pack == "python"

    def test_the_formatter_is_ruff_format_on_one_file(self) -> None:
        hook_set = HookSetFile().of_pack(PythonPack)
        assert hook_set is not None
        assert len(hook_set.formatters) == 1
        formatter = hook_set.formatters[0]
        assert formatter.name == "ruff format"
        assert formatter.pattern == r"\.py$"
        assert formatter.command == ["uv", "run", "ruff", "format", "{file}"]
        assert formatter.command.count("{file}") == 1
        assert formatter.needs == ["pyproject.toml"]

    @pytest.mark.parametrize(
        ("path", "matches"),
        [
            ("src/app.py", True),
            ("tests/test_app.py", True),
            ("README.md", False),
            ("src/app.ts", False),
        ],
    )
    def test_the_formatter_pattern_matches_only_python_files(self, path: str, matches: bool) -> None:
        hook_set = HookSetFile().of_pack(PythonPack)
        assert hook_set is not None
        assert bool(re.search(hook_set.formatters[0].pattern, path)) is matches

    def test_the_checks_are_the_four_pinned_ones_in_order(self) -> None:
        hook_set = HookSetFile().of_pack(PythonPack)
        assert hook_set is not None
        found = [(check.name, check.command, check.cost_class) for check in hook_set.checks]
        assert found == self.CHECKS
        assert all(check.needs == ["pyproject.toml"] for check in hook_set.checks)

    @pytest.mark.parametrize(
        ("path", "matches"),
        [
            ("tests/test_app.py", True),
            ("backend/tests/unit/test_app.py", True),
            ("src/app.py", False),
            ("src/mytests/app.py", False),
        ],
    )
    def test_the_pytest_collect_pattern_matches_only_paths_under_a_tests_folder(self, path: str, matches: bool) -> None:
        hook_set = HookSetFile().of_pack(PythonPack)
        assert hook_set is not None
        check = next(item for item in hook_set.checks if item.name == "pytest collect")
        assert bool(re.search(check.pattern, path)) is matches

    @pytest.mark.skipif(
        shutil.which("uv") is None or shutil.which("ruff") is None,
        reason="uv and ruff must be on the PATH",
    )
    def test_only_the_edited_file_is_formatted(self, tmp_path: Path) -> None:
        (tmp_path / "pyproject.toml").write_text('[project]\nname = "demo"\nversion = "0"\n', encoding="utf-8")
        messy = "x   =   {'a':1,\n 'b':2}\n"
        (tmp_path / "a.py").write_text(messy, encoding="utf-8")
        (tmp_path / "b.py").write_text(messy, encoding="utf-8")
        hook_set = HookSetFile().of_pack(PythonPack)
        assert hook_set is not None
        event = HookEvent(
            name=HookName.FORMAT_EDITED, tool="claude-code", cwd=str(tmp_path), paths=["a.py"], agent_id=None
        )
        asyncio.run(FormatEditedHook(sets=[hook_set]).decide(event, RuleHooksConfig()))
        assert (tmp_path / "a.py").read_text(encoding="utf-8") != messy
        assert (tmp_path / "b.py").read_text(encoding="utf-8") == messy
