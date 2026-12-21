from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.linter.file.enums import UnreadFileReason
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleStatus
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.module.adoption.linter.step.step import LinterStep
from hscaffold.module.adoption.scan.step.step import ScanStep
from tests.module.lifecycle.tty import TtyProbe

RUFF = '[tool.ruff.lint]\nselect = ["E", "F", "I"]\n'
MYPY = "[tool.mypy]\nstrict = true\n"
TSCONFIG = '{\n  "compilerOptions": {\n    "strict": true\n  }\n}\n'


def run(root: Path, files: Dict[str, str]) -> Tuple[AdoptState, LinterStep]:
    for name, text in files.items():
        (root / name).write_text(text, encoding="utf-8")
    probe = TtyProbe()
    console = TerminalConsole(probe=probe)
    registry = Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT])
    state = AdoptState(root=root)
    asyncio.run(ScanStep(state, console, registry).perform())
    step = LinterStep(state, console, registry)
    asyncio.run(step.perform())
    return state, step


class TestAcceptance:
    def test_a_ruff_family_is_a_rule_enforced_by_its_setting_and_cited_at_its_line(self, tmp_path: Path) -> None:
        state, _ = run(tmp_path, {"pyproject.toml": RUFF})
        cited = [rule for rule in state.rules if rule.sources[0].path == "pyproject.toml"]
        assert cited
        for rule in cited:
            assert rule.status == ExtractedRuleStatus.EXTRACTED
            assert rule.language == "python"
            assert rule.sources[0].line_start in (1, 2)
        assert any(rule.enforced and rule.enforcers for rule in cited)

    def test_a_python_and_a_typescript_strict_setting_give_two_rules_each_with_its_own_file_and_line(
        self, tmp_path: Path
    ) -> None:
        state, _ = run(tmp_path, {"pyproject.toml": MYPY, "tsconfig.json": TSCONFIG, "package.json": "{}"})
        python = [rule for rule in state.rules if rule.language == "python"]
        typescript = [rule for rule in state.rules if rule.language == "typescript"]
        assert [rule.sources[0].path for rule in python] == ["pyproject.toml"]
        assert [rule.sources[0].path for rule in typescript] == ["tsconfig.json"]
        assert python[0].sources[0].line_start == 2
        assert typescript[0].sources[0].line_start == 3

    def test_a_file_no_pack_can_read_is_listed_as_not_read_and_gives_no_rule(self, tmp_path: Path) -> None:
        state, step = run(tmp_path, {"pyproject.toml": MYPY, "pytest.ini": "[pytest]\naddopts = -q\n"})
        unread = [file for file in step.outcome.unread if file.path == "pytest.ini"]
        assert len(unread) == 1
        assert unread[0].reason == UnreadFileReason.NO_READER
        assert all(source.path != "pytest.ini" for rule in state.rules for source in rule.sources)

    def test_a_broken_pyproject_is_listed_with_its_error_and_the_other_files_are_still_read(
        self, tmp_path: Path
    ) -> None:
        state, step = run(
            tmp_path, {"pyproject.toml": "[tool.mypy\nstrict = true\n", "tsconfig.json": TSCONFIG, "package.json": "{}"}
        )
        unread = [file for file in step.outcome.unread if file.path == "pyproject.toml"]
        assert len(unread) == 1
        assert unread[0].reason == UnreadFileReason.UNPARSABLE
        assert "pyproject.toml" in unread[0].message
        assert [rule.language for rule in state.rules] == ["typescript"]

    def test_the_same_line_length_in_pyproject_and_editorconfig_is_one_rule_with_both_sources(
        self, tmp_path: Path
    ) -> None:
        pyproject = "[tool.ruff]\nline-length = 100\n"
        editorconfig = "root = true\n\n[*.py]\nmax_line_length = 100\n"
        state, _ = run(tmp_path, {"pyproject.toml": pyproject, ".editorconfig": editorconfig})
        both = [
            rule
            for rule in state.rules
            if {source.path for source in rule.sources} == {"pyproject.toml", ".editorconfig"}
        ]
        assert len(both) == 1
