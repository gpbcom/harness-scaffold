from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Tuple

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.host.host import HostFinding
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.module.adoption.pipeline.step.step import PipelineStep
from tests.module.lifecycle.tty import TtyProbe

WORKFLOW = ".github/workflows/ci.yml"
BAD_WORKFLOW = ".github/workflows/bad.yml"
PRE_COMMIT = ".pre-commit-config.yaml"


def a_token() -> str:
    """A fake token, built by concatenation so that no literal token sits in the repository."""
    return "ghp" + "_" + "a1B2c3D4e" * 4


def write(root: Path, relative: str, text: str) -> FileFinding:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return FileFinding(path=relative)


def write_workflow(root: Path, relative: str = WORKFLOW) -> FileFinding:
    return write(
        root,
        relative,
        "name: ci\non: [push]\njobs:\n  lint:\n    runs-on: ubuntu-latest\n    steps:\n"
        "      - uses: actions/checkout@v4\n      - run: ruff check .\n",
    )


def write_token_workflow(root: Path, token: str) -> FileFinding:
    return write(
        root,
        WORKFLOW,
        "name: ci\non: [push]\njobs:\n  lint:\n    runs-on: ubuntu-latest\n    steps:\n"
        f'      - env:\n          API_TOKEN: {token}\n        run: ruff check . --token "$API_TOKEN"\n',
    )


def write_bad_workflow(root: Path) -> FileFinding:
    return write(root, BAD_WORKFLOW, "jobs: [unclosed\n  lint: {\n")


def write_code_owners(root: Path) -> FileFinding:
    return write(root, "CODEOWNERS", "# Owners\n* @acme/core\n")


def write_pre_commit(root: Path) -> FileFinding:
    return write(
        root,
        PRE_COMMIT,
        "repos:\n  - repo: https://example.com/hooks\n    rev: v1\n    hooks:\n"
        "      - id: ruff\n      - id: mypy\n      - id: trailing-whitespace\n",
    )


def a_linter_rule(rule_id: str = "AR-01") -> ExtractedRule:
    return ExtractedRule(
        id=rule_id,
        statement="Python code is linted with ruff.",
        origin=ExtractedRuleOrigin.LINTER,
        sources=[
            RuleSource(
                kind=RuleSourceKind.LINTER_CONFIG,
                path="pyproject.toml",
                line_start=3,
                setting="tool.ruff",
                read_by="python",
                tool="ruff",
            )
        ],
        enforcers=["ruff"],
        enforced=True,
    )


def a_scan(
    root: Path,
    ci_files: Optional[List[FileFinding]] = None,
    hooks: Optional[List[FileFinding]] = None,
    code_owners: Optional[List[FileFinding]] = None,
    host: Optional[HostFinding] = None,
) -> ScanResult:
    return ScanResult(
        root=root,
        ci_files=ci_files or [],
        hooks=hooks or [],
        code_owners=code_owners or [],
        host=host if host is not None else HostFinding(),
    )


def a_step(
    root: Path, scan: Optional[ScanResult], rules: Optional[List[ExtractedRule]] = None
) -> Tuple[PipelineStep, AdoptState, TtyProbe]:
    probe = TtyProbe()
    state = AdoptState(root=root, scan=scan, rules=rules or [])
    registry = Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT])
    return PipelineStep(state, TerminalConsole(probe=probe), registry), state, probe
