from __future__ import annotations

import json
from pathlib import Path
from typing import Callable, Tuple

import pytest
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  rules: true
"""
RULE_PAGE = '# <a id="rule-1"></a>RULE-1: Title\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'
RULE_INDEX = '# Rules\n\n- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **Title.** A statement.\n'
GAP_TEST = "tests/test_gap.py"
REGISTRY = {"rules": {"RULE-1": [{"kind": "test", "path": GAP_TEST, "what": "Fails on the gap."}]}}


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A project with the rules module on, one rule and the test that enforces it, as the current folder."""
    files = {
        "harness.yaml": HARNESS_YAML,
        ".harness/rules/index.md": RULE_INDEX,
        ".harness/rules/pages/RULE-1.md": RULE_PAGE,
        ".harness/rules/enforcement.json": json.dumps(REGISTRY),
        GAP_TEST: "",
    }
    for relative, text in files.items():
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def invoke(project: Path) -> Callable[..., Result]:
    """Run hscaffold in the project with the Typer test runner."""

    def run(*arguments: str) -> Result:
        application = HscaffoldCommand().application()
        return CliRunner().invoke(application, list(arguments), prog_name="hscaffold", env=ENVIRONMENT, input="")

    return run


@pytest.fixture
def guarded(
    project: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Callable[..., Tuple[int, str]]:
    """Run hscaffold under the error report of the console script, which gives an error its exit code."""

    def run(*arguments: str) -> Tuple[int, str]:
        for key, value in ENVIRONMENT.items():
            monkeypatch.setenv(key, value)
        app = HscaffoldCommand().application()

        def application(prog_name: str) -> None:
            app(list(arguments), prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, HscaffoldCommand.NAME))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else int(ExitCode.SUCCESS)
        captured = capsys.readouterr()
        return code, captured.out + captured.err

    return run
