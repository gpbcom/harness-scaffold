from __future__ import annotations

import io
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.adoption.review.decision.decision import ReviewDecision
from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.module.adoption.review.file.file import ReviewFile


def a_rule(
    number: int,
    statement: Optional[str] = None,
    conflicts_with: Optional[List[str]] = None,
) -> ExtractedRule:
    rule_id = f"AR-{number:02d}"
    return ExtractedRule(
        id=rule_id,
        statement=statement or f"Rule number {number} holds.",
        origin=ExtractedRuleOrigin.LINTER,
        status=ExtractedRuleStatus.EXTRACTED,
        sources=[RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path="ruff.toml", line_start=number, read_by="python")],
        conflicts_with=conflicts_with or [],
    )


def three_rules() -> List[ExtractedRule]:
    return [a_rule(1), a_rule(2), a_rule(3)]


def conflicting_rules() -> List[ExtractedRule]:
    return [a_rule(1, conflicts_with=["AR-02"]), a_rule(2, conflicts_with=["AR-01"])]


def a_decision(
    rule: ExtractedRule, status: DecisionStatus, statement: Optional[str] = None, edited: Optional[str] = None
) -> ReviewDecision:
    return ReviewDecision(
        id=rule.id,
        statement=statement or rule.statement,
        status=status,
        edited_statement=edited,
    )


def save_decisions(root: Path, decisions: Sequence[ReviewDecision]) -> Path:
    file = ReviewFile(root)
    file.write(decisions)
    return file.path


def console_for(
    monkeypatch: pytest.MonkeyPatch, lines: List[str], interactive: bool = True
) -> Tuple[TerminalConsole, io.StringIO]:
    out = io.StringIO()
    keys = io.StringIO("".join(line + "\n" for line in lines))
    monkeypatch.setattr(out, "isatty", lambda: True)
    monkeypatch.setattr(keys, "isatty", lambda: interactive)
    environment: Dict[str, str] = {"TERM": "xterm-256color", "COLUMNS": "200"}
    probe = ModeProbe(environment=environment, stdout=out, stdin=keys)
    return TerminalConsole(probe), out


def snapshot(root: Path) -> Dict[str, str]:
    return {
        str(path.relative_to(root)): path.read_text(encoding="utf-8") if path.is_file() else ""
        for path in sorted(root.rglob("*"))
    }
