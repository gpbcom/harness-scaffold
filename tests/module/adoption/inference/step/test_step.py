from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.inference.config.config import InferenceConfig
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.model.module.adoption.scan.tool.tool import ToolFinding
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.inference.step.step import InferenceStep
from tests.module.lifecycle.tty import TtyProbe


def a_rule() -> ExtractedRule:
    source = RuleSource(kind=RuleSourceKind.AI_INSTRUCTION, path="CLAUDE.md", line_start=3, read_by="claude-code")
    return ExtractedRule(
        id="AR-01", statement="Run ruff before every commit.", origin=ExtractedRuleOrigin.INSTRUCTION, sources=[source]
    )


def a_scan(root: Path, tools: List[ToolFinding]) -> ScanResult:
    return ScanResult(root=root, ai_tools=tools)


def a_tool() -> ToolFinding:
    return ToolFinding(id="claude-code", name="Claude Code", files=[FileFinding(path="CLAUDE.md")])


def a_step(state: AdoptState) -> Tuple[InferenceStep, TtyProbe]:
    probe = TtyProbe(interactive=False)
    return InferenceStep(state, TerminalConsole(probe=probe), Registry()), probe


def words(text: str) -> str:
    return " ".join(text.split())


class TestInferenceStep:
    @pytest.fixture(autouse=True)
    def no_tool_on_the_path(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        empty = tmp_path / "bin"
        empty.mkdir()
        monkeypatch.setenv("PATH", str(empty))

    def test_it_is_the_step_of_the_inference_stage(self) -> None:
        assert InferenceStep.STAGE == AdoptStage.INFERENCE

    def test_switched_off_it_says_so_and_keeps_the_rules(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        state = AdoptState(
            root=tmp_path, scan=a_scan(tmp_path, [a_tool()]), rules=[a_rule()], inference=InferenceConfig(enabled=False)
        )
        step, probe = a_step(state)
        with caplog.at_level("INFO"):
            asyncio.run(step.execute())
        assert step.skip_reason == InferenceStep.NOT_RUN_LINE
        assert InferenceStep.NOT_RUN_LINE in words(probe.output.getvalue())
        assert state.rules == [a_rule()]
        assert step.exit_code == ExitCode.SUCCESS
        assert any(record.levelname == "INFO" and record.name == InferenceStep.__module__ for record in caplog.records)

    @pytest.mark.parametrize(
        ("found", "ai_tool"),
        [(False, None), (True, "no-such-tool")],
        ids=["no-ai-tool-in-the-scan", "unregistered-ai-tool"],
    )
    def test_with_no_tool_to_use_it_gives_the_reason_and_keeps_the_rules(
        self, found: bool, ai_tool: Optional[str], tmp_path: Path
    ) -> None:
        scan = a_scan(tmp_path, [a_tool()] if found else [])
        state = AdoptState(
            root=tmp_path, scan=scan, rules=[a_rule()], inference=InferenceConfig.model_validate({"ai-tool": ai_tool})
        )
        step, probe = a_step(state)
        asyncio.run(step.execute())
        assert step.skip_reason
        assert step.skip_reason != InferenceStep.NOT_RUN_LINE
        assert words(step.skip_reason) in words(probe.output.getvalue())
        assert state.rules == [a_rule()]
        assert step.exit_code == ExitCode.SUCCESS
