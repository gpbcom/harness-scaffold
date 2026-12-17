from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Callable, Dict, List

import pytest
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand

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
  tickets: true
  specs: true
"""
PHASE_PAGE = """\
# P1: Sample

## Epics

| Epic | Title |
| --- | --- |
| E1.1 | Sample epic |

### <a id="s01"></a>S01: Sample

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T1.01 Sample ticket | Opens a sample ([UC-F1-01](../../../02-functional/f01-sample/README.md), \
[BR-F1-01](../../../02-functional/f01-sample/README.md)). | `src/sample/` | The sample works. |
| T1.02 Unknown item | Cites a missing item ([UC-F1-99](../../../02-functional/f01-sample/README.md)). \
| `src/other/` | The sample works. |
"""
TICKET_GRAPH = {"tickets": {"T1.01": {"deps": [], "sprint": "S01"}, "T1.02": {"deps": [], "sprint": "S01"}}}
SPECIFICATIONS = {
    "02-functional/f01-sample/README.md": "# F1 Sample\n",
    "02-functional/f01-sample/use-cases/uc-f1-01-sample.md": "# UC-F1-01 Sample use case\n",
    "02-functional/f01-sample/business-rules/br-f1-01-sample.md": "# BR-F1-01 Sample rule\n",
    "02-functional/f01-sample/data/e-f1-01-sample.md": "# E-F1-01 Sample entity\n",
}
TICKET_WRITER_ANSWER = {
    "delivers": "A sample, opened from the roadmap.",
    "criteria": "1. **Given** a sample, **when** it runs, **then** it works.",
    "sections": "",
    "out-of-scope": "Nothing else.",
    "assumptions": [],
}
PLANNER_ANSWER = {
    "tasks": [
        {
            "id": "K01",
            "title": "Write the tests",
            "agent": "test-writer",
            "depends-on": [],
            "files": ["tests/sample/test_sample.py"],
            "brief": "Write the tests of the sample.",
            "done-when": "The tests fail for the right reason.",
            "covers": ["1"],
            "interface": "class Sample in src/sample/sample.py",
        },
        {
            "id": "K02",
            "title": "Write the code",
            "agent": "implementer",
            "depends-on": ["K01"],
            "files": ["src/sample/sample.py"],
            "brief": "Write the sample.",
            "done-when": "The tests pass.",
            "covers": ["1"],
            "interface": "class Sample in src/sample/sample.py",
        },
    ],
    "assumptions": [],
}
STAND_IN_SCRIPT = """\
import json
import sys
from pathlib import Path

if sys.argv[1:] == ["--version"]:
    sys.stdout.write("stand-in 1.0.0\\n")
    raise SystemExit(0)
prompt = sys.stdin.read()
answers = json.loads((Path(__file__).parent / "answers.json").read_text(encoding="utf-8"))
if "Agent: ticket-writer" in prompt:
    answer = answers["writer"]
elif "Agent: planner" in prompt:
    answer = answers["planner"]
else:
    answer = {}
sys.stdout.write(json.dumps({"result": json.dumps(answer), "is_error": False}))
"""


@pytest.fixture
def stand_in_claude(tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path_factory.mktemp("bin")
    script = folder / "stand_in.py"
    script.write_text(STAND_IN_SCRIPT, encoding="utf-8")
    if sys.platform == "win32":
        launcher = folder / "claude.cmd"
        launcher.write_text(f'@echo off\r\n"{sys.executable}" "{script}" %*\r\n', encoding="utf-8")
    else:
        launcher = folder / "claude"
        launcher.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{script}" "$@"\n', encoding="utf-8")
        launcher.chmod(0o755)
    answers = folder / "answers.json"
    answers.write_text(json.dumps({"writer": TICKET_WRITER_ANSWER, "planner": PLANNER_ANSWER}), encoding="utf-8")
    monkeypatch.setenv("PATH", str(folder) + os.pathsep + os.environ.get("PATH", ""))
    return folder


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stand_in_claude: Path) -> Path:
    root = tmp_path / "project"
    specs = root / "docs" / "specs"
    phases = specs / "00-vision" / "roadmap" / "phases"
    (phases / "gantt").mkdir(parents=True)
    (root / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
    (phases / "01-p1-sample.md").write_text(PHASE_PAGE, encoding="utf-8")
    (phases / "gantt" / "ticket-graph.json").write_text(json.dumps(TICKET_GRAPH), encoding="utf-8")
    for name, text in SPECIFICATIONS.items():
        page = specs / name
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(text, encoding="utf-8")
    monkeypatch.chdir(root)
    return root


@pytest.fixture
def invoke(project: Path) -> Callable[[List[str]], Result]:
    def run(arguments: List[str]) -> Result:
        application = HscaffoldCommand().application()
        return CliRunner().invoke(application, arguments, prog_name="hscaffold", env=ENVIRONMENT, input="")

    return run


@pytest.fixture
def snapshot(project: Path) -> Callable[[], Dict[str, bytes]]:
    def take() -> Dict[str, bytes]:
        return {
            path.relative_to(project).as_posix(): path.read_bytes()
            for path in sorted(project.rglob("*"))
            if path.is_file()
        }

    return take
