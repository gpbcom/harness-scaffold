from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# First-party imports
from tests.module.rule.efficiency.fact.helpers import a_call, with_timings

PHASES = "docs/specs/00-vision/roadmap/phases"
PAGE = f"{PHASES}/parallel-plan.md"
CHART = f"{PHASES}/gantt/parallel-plan.html"
GRAPH = f"{PHASES}/gantt/ticket-graph.json"
BRANCH = "develop"
FIRST_DAY = "2026-03-02"
MERGE_DAYS = ("2026-03-04", "2026-03-06", "2026-03-10", "2026-03-11")
LATER_DAY = "2026-03-20"
HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: plain
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: true
  specs: true
  board: true
"""
PHASE_PAGES: Tuple[Tuple[str, str], ...] = (("0", "01-p0-foundations.md"), ("1", "02-p1-screens.md"))
PHASE_NAMES: Dict[str, str] = {"0": "Foundations", "1": "Screens"}


@dataclass(frozen=True)
class SampleTicket:
    """One ticket of the sample roadmap."""

    ticket: str
    size: str
    area: str
    deps: Tuple[str, ...] = ()
    measured_s: Optional[int] = None


SAMPLE: Tuple[SampleTicket, ...] = (
    SampleTicket("T0.01", "S", "src/core", measured_s=3600),
    SampleTicket("T0.02", "M", "src/core", ("T0.01",), measured_s=7200),
    SampleTicket("T0.03", "M", "src/app", ("T0.01",)),
    SampleTicket("T1.01", "S", "frontend/app", ("T0.02",)),
    SampleTicket("T1.02", "M", "src/app", ("T0.03",)),
    SampleTicket("T1.03", "S", "frontend/app", ("T1.01",)),
)

MEASURED_THREE_OF_ONE_SIZE: Tuple[SampleTicket, ...] = (
    SampleTicket("T0.01", "S", "src/core", measured_s=3600),
    SampleTicket("T0.02", "S", "src/core", ("T0.01",), measured_s=7200),
    SampleTicket("T0.03", "S", "src/app", ("T0.01",), measured_s=21600),
    SampleTicket("T0.04", "M", "src/app", ("T0.03",), measured_s=7200),
    SampleTicket("T1.01", "L", "frontend/app", ("T0.02",)),
)


def git(root: Path, *arguments: str, day: Optional[str] = None) -> str:
    """Run Git in the sample repository, the commit dated at noon UTC of ``day`` when one is given."""
    environment = dict(os.environ)
    if day:
        environment["GIT_AUTHOR_DATE"] = environment["GIT_COMMITTER_DATE"] = f"{day}T12:00:00+00:00"
    done = subprocess.run(
        ["git", *arguments], cwd=root, check=True, capture_output=True, encoding="utf-8", env=environment
    )
    return done.stdout


def write(path: Path, text: str) -> None:
    """Write a UTF-8 file with ``\\n`` line ends, its folder created."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def phase_page(number: str, tickets: List[SampleTicket]) -> str:
    """Give the text of one phase page, as the roadmap writes it."""
    rows = "".join(
        f"| {item.ticket} Sample ticket {item.ticket} | Delivers a sample. | `{item.area}` | It passes. |\n"
        for item in tickets
    )
    return (
        f"# 🛣️ P{number}: {PHASE_NAMES[number]}\n\n"
        '### <a id="s01"></a>S01: Sample\n\n'
        "| Ticket | Delivers | Where | Done when |\n"
        "| --- | --- | --- | --- |\n" + rows
    )


def graph_text(tickets: Tuple[SampleTicket, ...]) -> str:
    """Give the text of the ticket graph of the sample."""
    graph = {
        "hours": {"agent": {"S": 2, "M": 4, "L": 8}, "human": {"S": 1, "M": 2, "L": 4}, "per_day": 8},
        "lanes": [["serial", 1, 1.0], ["k2", 2, 1.0]],
        "tickets": {
            item.ticket: {"deps": list(item.deps), "area": item.area, "size": item.size, "sprint": "S01"}
            for item in tickets
        },
    }
    return json.dumps(graph, indent=2) + "\n"


def merge(root: Path, ticket: str, day: str) -> None:
    """Merge a ticket on the development branch: a commit whose subject names it."""
    git(root, "commit", "-q", "--allow-empty", "-m", f"{ticket}: sample", day=day)


def a_sample_roadmap(root: Path, tickets: Tuple[SampleTicket, ...] = SAMPLE) -> Path:
    """Build the sample project: two phases, a ticket graph, the measured tickets merged on ``develop``."""
    root.mkdir(parents=True, exist_ok=True)
    git(root, "init", "-q", "-b", BRANCH)
    git(root, "config", "user.email", "test@example.com")
    git(root, "config", "user.name", "Test")
    git(root, "config", "core.autocrlf", "false")
    write(root / "harness.yaml", HARNESS_YAML)
    for number, name in PHASE_PAGES:
        members = [item for item in tickets if item.ticket.startswith(f"T{number}.")]
        write(root / PHASES / name, phase_page(number, members))
    write(root / GRAPH, graph_text(tickets))
    measured = [item for item in tickets if item.measured_s is not None]
    for item in measured:
        with_timings(root, item.ticket, [a_call(f"{item.ticket}-1", seconds=item.measured_s or 0)])
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Sample roadmap", day=FIRST_DAY)
    for item, day in zip(measured, MERGE_DAYS, strict=False):
        merge(root, item.ticket, day)
    git(root, "commit", "-q", "--allow-empty", "-m", "Tidy the sample", day=LATER_DAY)
    return root


def changes(root: Path) -> List[str]:
    """List what differs from the last commit, every untracked file named."""
    return sorted(git(root, "status", "--porcelain", "--untracked-files=all").splitlines())
