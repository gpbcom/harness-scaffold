from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.instruction.step.step import InstructionStep
from hscaffold.module.adoption.scan.scan import ProjectScan
from hscaffold.module.adoption.scan.step.step import ScanStep
from hscaffold.module.adoption.step.registry.registry import AdoptStepRegistry
from tests.module.lifecycle.tty import TtyProbe

SECRET = "Hunter2-Tango"


def a_project(root: Path, files: Dict[str, str]) -> Path:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


def a_step(root: Path) -> Tuple[InstructionStep, AdoptState, TtyProbe]:
    registry = Registry()
    state = AdoptState(root=root, scan=asyncio.run(ProjectScan(root, registry).scan()))
    probe = TtyProbe()
    return InstructionStep(state, TerminalConsole(probe=probe), registry), state, probe


def run(root: Path) -> Tuple[InstructionStep, AdoptState, TtyProbe]:
    step, state, probe = a_step(root)
    asyncio.run(step.execute())
    assert step.exit_code == ExitCode.SUCCESS
    return step, state, probe


def cited(rule: ExtractedRule) -> List[Tuple[str, int, int]]:
    return [(source.path, source.line_start or 0, source.line_end or source.line_start or 0) for source in rule.sources]


def rule_of(rules: List[ExtractedRule], text: str) -> ExtractedRule:
    matching = [rule for rule in rules if text in rule.statement]
    assert len(matching) == 1, f"expected one rule with {text!r} in {[rule.statement for rule in rules]}"
    return matching[0]


class TestInstructionStep:
    def test_it_is_the_step_of_the_instruction_stage(self) -> None:
        assert InstructionStep.STAGE == AdoptStage.INSTRUCTION

    def test_a_claude_file_and_a_cursor_rule_give_five_rules_citing_their_lines(self, tmp_path: Path) -> None:
        root = a_project(
            tmp_path,
            {
                "CLAUDE.md": "- Keep functions short.\n- Name tests as sentences.\n- Log before raising.\n",
                ".cursor/rules/style.mdc": (
                    "---\ndescription: Style\nglobs: '**/*.py'\nalwaysApply: true\n---\n"
                    "- Prefer small functions.\n- Avoid global state.\n"
                ),
            },
        )
        _, state, _ = run(root)
        assert len(state.rules) == 5
        assert all(len(rule.sources) == 1 for rule in state.rules)
        citations = sorted(cited(rule)[0] for rule in state.rules)
        assert citations == [
            (".cursor/rules/style.mdc", 6, 6),
            (".cursor/rules/style.mdc", 7, 7),
            ("CLAUDE.md", 1, 1),
            ("CLAUDE.md", 2, 2),
            ("CLAUDE.md", 3, 3),
        ]
        assert all(rule.sources[0].kind == RuleSourceKind.AI_INSTRUCTION for rule in state.rules)

    def test_a_project_with_only_a_pyproject_gives_no_rule_and_no_gap(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, {"pyproject.toml": '[project]\nname = "demo"\n'})
        step, state, _ = run(root)
        assert state.rules == []
        assert step.extraction is not None
        assert step.extraction.gaps == []

    def test_an_include_of_the_claude_file_gives_the_rules_of_the_included_file(self, tmp_path: Path) -> None:
        root = a_project(
            tmp_path, {"CLAUDE.md": "@AGENT.md\n", "AGENT.md": "- Keep functions short.\n- Avoid global state.\n"}
        )
        _, state, _ = run(root)
        assert len(state.rules) == 2
        assert {source.path for rule in state.rules for source in rule.sources} == {"AGENT.md"}

    def test_a_rule_without_an_enforcer_is_unenforced_and_one_with_a_script_is_enforced(self, tmp_path: Path) -> None:
        root = a_project(
            tmp_path,
            {"CLAUDE.md": "- Keep functions short.\n- Run `scripts/check.py` before a commit.\n"},
        )
        _, state, _ = run(root)
        loose = rule_of(state.rules, "Keep functions short")
        checked = rule_of(state.rules, "before a commit")
        assert loose.enforced is False
        assert loose.enforcers == []
        assert checked.enforced is True
        assert checked.enforcers == ["scripts/check.py"]

    def test_a_secret_is_never_printed_logged_or_kept_but_its_source_is(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = a_project(tmp_path, {"CLAUDE.md": f"- Connect to the database with password: {SECRET}.\n"})
        step, state, probe = a_step(root)
        with caplog.at_level("DEBUG"):
            asyncio.run(step.execute())
        assert any(
            (source.path, source.line_start) == ("CLAUDE.md", 1) for rule in state.rules for source in rule.sources
        )
        assert SECRET not in probe.output.getvalue()
        assert SECRET not in caplog.text
        assert SECRET not in "".join(rule.model_dump_json() for rule in state.rules)
        assert step.extraction is not None
        assert SECRET not in step.extraction.model_dump_json()

    def test_a_file_that_is_not_utf8_is_a_gap_and_the_other_files_are_still_read(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, {"GEMINI.md": "- Avoid global state.\n"})
        (root / "CLAUDE.md").write_bytes(b"- Use tabs.\n\xff\xfe\xfa\n")
        step, state, _ = run(root)
        assert step.extraction is not None
        encoding = [gap for gap in step.extraction.gaps if gap.reason == InstructionGapReason.ENCODING]
        assert [gap.path for gap in encoding] == ["CLAUDE.md"]
        assert len(state.rules) == 1
        assert cited(state.rules[0]) == [("GEMINI.md", 1, 1)]

    def test_the_same_rule_in_two_files_is_one_rule_with_both_sources(self, tmp_path: Path) -> None:
        text = "- Run the tests before every commit.\n"
        root = a_project(tmp_path, {"CLAUDE.md": text, "AGENTS.md": text})
        _, state, _ = run(root)
        assert len(state.rules) == 1
        assert sorted(cited(state.rules[0])) == [("AGENTS.md", 1, 1), ("CLAUDE.md", 1, 1)]

    def test_the_rules_already_in_the_state_are_kept_and_the_new_ids_follow_theirs(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, {"CLAUDE.md": "- Keep functions short.\n"})
        step, state, _ = a_step(root)
        earlier = ExtractedRule(
            id="AR-07",
            statement="Pin every dependency.",
            origin=ExtractedRuleOrigin.LINTER,
            sources=[RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path="pyproject.toml", read_by="python")],
        )
        state.rules = [earlier]
        asyncio.run(step.execute())
        assert state.rules[0] == earlier
        assert len(state.rules) == 2
        assert state.rules[1].id == "AR-08"

    def test_the_summary_is_printed(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, {"CLAUDE.md": "- Keep functions short.\n"})
        step, _, probe = run(root)
        assert step.extraction is not None
        assert "Read 1 instruction files: 1 rules" in probe.output.getvalue()

    def test_the_instruction_step_is_registered_right_after_the_scan(self) -> None:
        steps = AdoptStepRegistry().steps()
        assert ScanStep in steps
        assert steps.index(InstructionStep) == steps.index(ScanStep) + 1
