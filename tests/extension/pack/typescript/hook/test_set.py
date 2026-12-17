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
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.module.rule.hook.enums import HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.format.format import FormatEditedHook
from hscaffold.module.rule.hook.set.set import HookSetFile


class TestTypeScriptHookSet:
    PATTERN: str = r"\.(ts|tsx|mts|cts|vue)$"
    CHECKS: List[Tuple[str, List[str], List[str], CostClass]] = [
        ("eslint", ["pnpm", "exec", "eslint", "{files}"], ["package.json"], CostClass.LIGHT),
        (
            "prettier check",
            ["pnpm", "exec", "prettier", "--check", "{files}"],
            ["package.json", "node_modules/.bin/prettier"],
            CostClass.LIGHT,
        ),
        ("typecheck", ["pnpm", "run", "typecheck"], ["package.json"], CostClass.LIGHT),
    ]

    def test_the_set_belongs_to_the_typescript_pack(self) -> None:
        hook_set = HookSetFile().of_pack(TypeScriptPack)
        assert hook_set is not None
        assert hook_set.pack == "typescript"

    def test_the_formatter_is_prettier_on_one_file(self) -> None:
        hook_set = HookSetFile().of_pack(TypeScriptPack)
        assert hook_set is not None
        assert len(hook_set.formatters) == 1
        formatter = hook_set.formatters[0]
        assert formatter.name == "prettier"
        assert formatter.pattern == self.PATTERN
        assert formatter.command == ["pnpm", "exec", "prettier", "--write", "{file}"]
        assert formatter.command.count("{file}") == 1
        assert formatter.needs == ["package.json", "node_modules/.bin/prettier"]

    @pytest.mark.parametrize(
        ("path", "matches"),
        [
            ("src/app.ts", True),
            ("src/App.vue", True),
            ("src/a.tsx", True),
            ("main.py", False),
            ("notes.md", False),
        ],
    )
    def test_the_formatter_pattern_matches_only_typescript_files(self, path: str, matches: bool) -> None:
        hook_set = HookSetFile().of_pack(TypeScriptPack)
        assert hook_set is not None
        assert bool(re.search(hook_set.formatters[0].pattern, path)) is matches

    def test_the_checks_are_the_three_pinned_ones_in_order(self) -> None:
        hook_set = HookSetFile().of_pack(TypeScriptPack)
        assert hook_set is not None
        found = [(check.name, check.command, check.needs, check.cost_class) for check in hook_set.checks]
        assert found == self.CHECKS
        assert all(check.pattern == self.PATTERN for check in hook_set.checks)

    @pytest.mark.skipif(shutil.which("pnpm") is None, reason="pnpm must be on the PATH")
    def test_only_the_edited_file_is_formatted(self, tmp_path: Path) -> None:
        prettier = tmp_path / "node_modules" / ".bin" / "prettier"
        if not prettier.exists():
            pytest.skip("prettier cannot be prepared in the project")
        (tmp_path / "package.json").write_text('{"name": "demo", "version": "0.0.0"}\n', encoding="utf-8")
        messy = "const   x  =  {a:1,\n b:2}\n"
        (tmp_path / "a.ts").write_text(messy, encoding="utf-8")
        (tmp_path / "b.ts").write_text(messy, encoding="utf-8")
        hook_set = HookSetFile().of_pack(TypeScriptPack)
        assert hook_set is not None
        event = HookEvent(
            name=HookName.FORMAT_EDITED, tool="claude-code", cwd=str(tmp_path), paths=["a.ts"], agent_id=None
        )
        asyncio.run(FormatEditedHook(sets=[hook_set]).decide(event, RuleHooksConfig()))
        assert (tmp_path / "a.ts").read_text(encoding="utf-8") != messy
        assert (tmp_path / "b.ts").read_text(encoding="utf-8") == messy
