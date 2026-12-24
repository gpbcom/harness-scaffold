from __future__ import annotations

import asyncio
import hashlib
from datetime import UTC, datetime
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.adoption.install.install import AdoptionInstall
from hscaffold.module.adoption.scan.step.step import ScanStep
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from tests.module.lifecycle.tty import TtyProbe

VERSION = "1.2.3"
MOMENT = datetime(2026, 12, 3, 10, 15, 2, tzinfo=UTC)
RUN_ID = "2026-12-03T10-15-02Z"
BACKUPS = f".hscaffold/adoption/backups/{RUN_ID}"
CLAUDE_MD = b"# Demo\n\nThe instructions the team wrote.\n"
PYPROJECT = b'[project]\nname = "demo"\nversion = "0.1.0"\nrequires-python = ">=3.13"\n'
TYPED = "Functions are typed."
SORTED = "Imports are sorted."
FAILING_SUBJECT = "claude-code"
FAILING_FIX = "Run hscaffold upgrade."


class StandInDoctor(Doctor):
    """A doctor that gives the diagnosis the test chose, without examining any file."""

    def __init__(self, root: Path, home: Path, failing: bool = False) -> None:
        super().__init__(ScopeRoots(project=root, home=home), VERSION)
        self.failing = failing
        self.calls = 0

    ############################
    # Publicly Exposed Methods #
    ############################

    async def diagnose(self) -> Diagnostic:
        self.calls += 1
        checks = [
            DoctorCheck(
                section=CheckSection.PROJECT_SCOPE, status=CheckStatus.OK, subject="overrides", detail="0 applied"
            )
        ]
        if self.failing:
            checks.append(
                DoctorCheck(
                    section=CheckSection.PROJECT_SCOPE,
                    status=CheckStatus.FAIL,
                    subject=FAILING_SUBJECT,
                    detail="not ready",
                    fix=FAILING_FIX,
                )
            )
            checks.append(
                DoctorCheck(section=CheckSection.GIT_HOST, status=CheckStatus.WARN, subject="github", detail="not read")
            )
        return Diagnostic(engine_version=VERSION, checks=checks)


def a_project(root: Path) -> Path:
    (root / "src").mkdir(parents=True)
    (root / "CLAUDE.md").write_bytes(CLAUDE_MD)
    (root / "pyproject.toml").write_bytes(PYPROJECT)
    (root / "src" / "app.py").write_bytes(b"VALUE = 1\n")
    return root


def a_rule(
    number: int, statement: str, status: ExtractedRuleStatus = ExtractedRuleStatus.CONFIRMED, enforced: bool = False
) -> ExtractedRule:
    return ExtractedRule(
        id=f"AR-{number:02d}",
        statement=statement,
        origin=ExtractedRuleOrigin.LINTER,
        status=status,
        sources=[
            RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path="pyproject.toml", line_start=number, read_by="python")
        ],
        enforcers=["ruff"] if enforced else [],
        enforced=enforced,
    )


def two_rules() -> List[ExtractedRule]:
    return [a_rule(1, TYPED), a_rule(2, SORTED, enforced=True)]


def a_gap() -> ScanGap:
    return ScanGap(kind=GapKind.NOT_READ, part=ScanPart.FILE, subject="notes/locked.md", reason="no permission")


def a_state(root: Path, rules: Optional[Sequence[ExtractedRule]] = None) -> AdoptState:
    state = AdoptState(root=root)
    probe = TtyProbe(interactive=False)
    asyncio.run(ScanStep(state, TerminalConsole(probe=probe), Registry()).execute())
    state.rules = list(two_rules() if rules is None else rules)
    return state


def an_install(
    state: AdoptState,
    home: Path,
    options: Optional[AdoptOptions] = None,
    answers: str = "",
    interactive: bool = False,
    doctor: Optional[Doctor] = None,
    real_doctor: bool = False,
) -> Tuple[AdoptionInstall, TtyProbe]:
    probe = TtyProbe(answers=answers, interactive=interactive)
    if doctor is None and not real_doctor:
        doctor = StandInDoctor(state.root, home)
    install = AdoptionInstall(
        state,
        TerminalConsole(probe=probe),
        Registry(),
        options or AdoptOptions(),
        VERSION,
        home=home,
        doctor=doctor,
        clock=lambda: MOMENT,
    )
    return install, probe


def files_of(root: Path, skipped: str = ".hscaffold") -> Dict[str, bytes]:
    """Take every file of a project, the engine's own folder left out."""
    found: Dict[str, bytes] = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if path.is_file() and relative.parts[0] != skipped:
            found[relative.as_posix()] = path.read_bytes()
    return found


def folder_hash(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        digest.update(path.relative_to(root).as_posix().encode("utf-8"))
        digest.update(b"\0" + (path.read_bytes() if path.is_file() else b"") + b"\0")
    return digest.hexdigest()
