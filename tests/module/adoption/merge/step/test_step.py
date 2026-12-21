from __future__ import annotations

import asyncio
import io
from pathlib import Path
from typing import List

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.merge.step.step import MergeStep


class TestMergeStep:
    def some_rules(self) -> List[ExtractedRule]:
        return [
            ExtractedRule(
                id=f"AR-0{number}",
                statement="Lines at most 120.",
                origin=ExtractedRuleOrigin.INSTRUCTION,
                sources=[RuleSource(kind=RuleSourceKind.AI_INSTRUCTION, path=path, read_by="pack")],
            )
            for number, path in ((1, "CLAUDE.md"), (2, "AGENTS.md"))
        ]

    def a_step(self, root: Path) -> MergeStep:
        probe = ModeProbe(environment={}, stdout=io.StringIO(), stdin=io.StringIO())
        state = AdoptState(root=root, rules=self.some_rules())
        registry = Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT])
        return MergeStep(state, TerminalConsole(probe), registry)

    def test_it_is_the_step_of_the_merge_stage(self) -> None:
        assert MergeStep.STAGE == AdoptStage.MERGE

    def test_execute_leaves_the_rules_merged_and_the_exit_code_at_success(self, tmp_path: Path) -> None:
        step = self.a_step(tmp_path)
        asyncio.run(step.execute())
        assert [rule.id for rule in step.state.rules] == ["AR-01"]
        assert [source.path for source in step.state.rules[0].sources] == ["CLAUDE.md", "AGENTS.md"]
        assert step.exit_code == ExitCode.SUCCESS
