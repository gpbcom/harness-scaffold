from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.rule.efficiency.phase.phase import PhaseFacts
from hscaffold.model.module.rule.efficiency.ticket.ticket import TicketFacts
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.rule.efficiency.writing.writing import EfficiencyReportWriting

PHASE = "P5"
BRANCH = "feature/code-graphs-p5"

HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: github
  development-branch: develop
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: true
"""

DRAW_SCRIPT = """\
import sys
from pathlib import Path

folder = Path(sys.argv[1])
graph = folder / ".graphify"
graph.mkdir(exist_ok=True)
(graph / "graph.svg").write_text("<svg>" + str(folder) + "</svg>", encoding="utf-8")
"""

FAILING_SCRIPT = """\
import sys

sys.exit(3)
"""


def git(root: Path, *arguments: str) -> str:
    """Run git in ``root`` and return its output, stripped."""
    result = subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *arguments],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout.strip()


def a_project(tmp_path: Path) -> Path:
    """Build a Git project on ``develop`` with a valid ``harness.yaml`` and two tracked README folders."""
    root = tmp_path / "project"
    (root / "src" / "pkg").mkdir(parents=True)
    (root / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
    (root / "README.md").write_text("# Demo\n", encoding="utf-8")
    (root / "src" / "pkg" / "README.md").write_text("# Pkg\n", encoding="utf-8")
    git(root, "init", "-b", "develop")
    git(root, "config", "user.name", "Test")
    git(root, "config", "user.email", "test@example.com")
    git(root, "config", "commit.gpgsign", "false")
    git(root, "add", "-A")
    git(root, "commit", "-m", "Start the project")
    return root


def a_draw_command(tmp_path: Path, failing: bool = False) -> Tuple[str, ...]:
    """Write a stand-in draw script beside the project and return the command that runs it."""
    script = tmp_path / ("failing_draw.py" if failing else "draw.py")
    script.write_text(FAILING_SCRIPT if failing else DRAW_SCRIPT, encoding="utf-8")
    return (sys.executable, str(script), "{folder}")


def a_facts(done: bool = True) -> PhaseFacts:
    """Build the facts of P5, with a second ticket that is done only when ``done`` is true."""
    return PhaseFacts(
        phase=PHASE,
        tickets=[TicketFacts(ticket="T5.01", done=True), TicketFacts(ticket="T5.02", done=done)],
    )


def a_reader(facts: PhaseFacts) -> PhaseFactsReader:
    """Build a facts reader that returns ``facts`` whatever the phase."""

    class StandInReader(PhaseFactsReader):
        """Return the given facts."""

        def __init__(self) -> None:
            self.facts = facts

        async def read(self, phase: str) -> PhaseFacts:
            return self.facts

    return StandInReader()


def a_writing(code: ExitCode) -> EfficiencyReportWriting:
    """Build a writing that records the phase of each call in ``calls`` and returns ``code``."""

    class StandInWriting(EfficiencyReportWriting):
        """Record each call and return the given code."""

        def __init__(self) -> None:
            self.calls: List[str] = []
            self.code = code

        async def write(self, phase: str) -> ExitCode:
            self.calls.append(phase)
            return self.code

    return StandInWriting()
