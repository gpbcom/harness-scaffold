from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.linter.step.step import LinterStep
from hscaffold.module.adoption.linter.view.view import LinterView
from tests.module.lifecycle.tty import TtyProbe


def an_old_rule(number: int) -> ExtractedRule:
    return ExtractedRule(
        id=f"AR-{number:02d}",
        statement=f"Old rule {number}",
        origin=ExtractedRuleOrigin.LINTER,
        status=ExtractedRuleStatus.EXTRACTED,
        sources=[RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path="old.toml", line_start=1, read_by="python")],
        language="python",
    )


def a_step(
    root: Path, scan: bool = True, rules: Optional[List[ExtractedRule]] = None
) -> Tuple[LinterStep, AdoptState, TtyProbe]:
    probe = TtyProbe()
    languages = [
        LanguageFinding(
            id="python", name="Python", folders=["."], package_manager="uv", config_files=["pyproject.toml"]
        )
    ]
    result = ScanResult(root=root, languages=languages) if scan else None
    state = AdoptState(root=root, scan=result, rules=rules or [])
    registry = Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT])
    return LinterStep(state, TerminalConsole(probe=probe), registry), state, probe


class TestLinterStep:
    def test_it_is_the_step_of_the_linter_stage(self) -> None:
        assert LinterStep.STAGE == AdoptStage.LINTER

    def test_without_a_scan_nothing_changes_and_a_warning_is_logged(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        step, state, probe = a_step(tmp_path, scan=False, rules=[an_old_rule(3)])
        with caplog.at_level("WARNING"):
            asyncio.run(step.perform())
        assert [rule.id for rule in state.rules] == ["AR-03"]
        assert step.outcome.rules == []
        assert probe.output.getvalue() == ""
        assert any(record.levelname == "WARNING" for record in caplog.records)

    def test_the_rules_are_appended_after_the_existing_ones_and_numbered_on_from_the_highest(
        self, tmp_path: Path
    ) -> None:
        (tmp_path / "pyproject.toml").write_text("[tool.ruff]\nline-length = 100\n", encoding="utf-8")
        step, state, _ = a_step(tmp_path, rules=[an_old_rule(1), an_old_rule(7)])
        asyncio.run(step.perform())
        assert [rule.id for rule in state.rules[:2]] == ["AR-01", "AR-07"]
        assert state.rules[2].id == "AR-08"
        assert len(state.rules) == 2 + len(step.outcome.rules)
        assert step.outcome.rules

    def test_the_numbering_starts_at_one_when_the_state_holds_no_rule(self, tmp_path: Path) -> None:
        (tmp_path / "pyproject.toml").write_text("[tool.ruff]\nline-length = 100\n", encoding="utf-8")
        step, state, _ = a_step(tmp_path)
        asyncio.run(step.perform())
        assert state.rules[0].id == "AR-01"

    def test_the_outcome_is_set_and_printed(self, tmp_path: Path) -> None:
        (tmp_path / "pyproject.toml").write_text("[tool.ruff]\nline-length = 100\n", encoding="utf-8")
        step, _, probe = a_step(tmp_path)
        asyncio.run(step.perform())
        count = len(step.outcome.rules)
        assert count > 0
        assert LinterView.RULES_LINE.format(count=count) in probe.output.getvalue()
