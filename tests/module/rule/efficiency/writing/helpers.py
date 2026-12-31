from __future__ import annotations

import io
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import yaml
from pydantic import JsonValue

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.module.rule.efficiency.phase.phase import PhaseFacts
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.rule.efficiency.writing.writing import EfficiencyReportWriting
from tests.module.rule.efficiency.writing.stand_in_analyst import StandInAnalystAdapter

PREVIOUS_MARKER = "PREVIOUS-REPORT-MARKER"
PRIORITIES = ["before-next-phase", "during-phase", "when-convenient"]


def a_ticket(
    ticket: str,
    done: bool,
    calls: int,
    agent_time_s: Optional[int],
    tokens: Optional[Dict[str, Dict[str, int]]],
    events: int,
) -> Dict[str, JsonValue]:
    """Build the kebab-case data of one ticket's facts."""
    token_data: Optional[Dict[str, JsonValue]] = None
    if tokens is not None:
        token_data = {agent: {model: count for model, count in models.items()} for agent, models in tokens.items()}
    return {
        "ticket": ticket,
        "done": done,
        "calls": calls,
        "agent-time-s": agent_time_s,
        "tokens": token_data,
        "events": [f"Event {number} of {ticket}." for number in range(events)],
        "pull-request-open-s": None,
    }


def sample_facts(phase: str = "P3", last_done: bool = True) -> PhaseFacts:
    """Give the facts of three tickets of ``phase``, the last one not done when ``last_done`` is False.

    Totals: 9 calls, 3600 s of agent time, 3 events and 3800 tokens.
    """
    tickets: List[JsonValue] = [
        a_ticket("T3.01", True, 2, 600, {"implementer": {"big-model": 1000}}, 2),
        a_ticket("T3.02", True, 3, 1200, {"implementer": {"big-model": 2000}, "reviewer": {"big-model": 500}}, 1),
        a_ticket("T3.03", last_done, 4, 1800, {"reviewer": {"mid-model": 300}}, 0),
    ]
    return PhaseFacts.model_validate({"phase": phase, "tickets": tickets, "host-available": False})


def valid_report(phase: str = "P3") -> str:
    """Give a report of ``sample_facts`` that the check accepts: only figures of the facts, ``not known`` otherwise."""
    return f"""\
# Efficiency report of {phase}

> Written from the facts of 2026-12-03

## At a glance

3 tickets, 3 done, 9 calls, as T3.01 to T3.03 show.

```mermaid
flowchart LR
    Tickets --> Levers
```

## Time

Agent time was 3600 s, which is 60 min.

## Tokens

The tickets used 3800 tokens, of which 1000 by T3.01.

## Rework

Verify and review rounds: not known.

## Gaps

Harness gaps met: not known.

## Person load

Review and decision time: not known.

## Levers

| Lever | Evidence | Expected gain | Cost | Rule or file | Priority |
| --- | --- | --- | --- | --- | --- |
| LV-{phase}-01 | 9 calls in 3 tickets | Fewer calls | S | TKT-4 | before-next-phase |
| LV-{phase}-02 | 3800 tokens | Fewer tokens | M | `src/hscaffold/` | when-convenient |

## Sources

`docs/tickets/T3.01/PROGRESS.md` and REQ-T06-07.
"""


def a_console() -> Tuple[TerminalConsole, io.StringIO]:
    """Build a plain console that prints on a string."""
    stream = io.StringIO()
    return TerminalConsole(ModeProbe(plain=True, stdout=stream)), stream


def a_reader(root: Path, facts: PhaseFacts) -> PhaseFactsReader:
    """Build a reader that gives ``facts`` without reading the repository."""

    class StandInFactsReader(PhaseFactsReader):
        """A facts reader that answers the facts it was built with."""

        async def read(self, phase: str) -> PhaseFacts:
            return facts

    return StandInFactsReader(root)


def a_harness(root: Path, tools: Optional[List[str]] = None) -> None:
    """Write a valid ``harness.yaml`` with the rules module on, unless the project already holds one."""
    root.mkdir(parents=True, exist_ok=True)
    path = root / "harness.yaml"
    if path.exists():
        return
    ids = ["claude-code"] if tools is None else tools
    data = {
        "project": {"name": "demo"},
        "languages": [],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": tool, "scope": "project"} for tool in ids],
        "modules": {"rules": True},
    }
    path.write_text(yaml.safe_dump(data), encoding="utf-8")


def a_checkout(root: Path) -> None:
    """Make ``root`` a Git checkout with one commit."""
    root.mkdir(parents=True, exist_ok=True)
    (root / "README.md").write_text("# Sample\n", encoding="utf-8")
    for arguments in (
        ["init", "--quiet"],
        ["config", "user.name", "Sample"],
        ["config", "user.email", "sample@example.invalid"],
        ["config", "commit.gpgsign", "false"],
        ["add", "--all"],
        ["commit", "--quiet", "--message", "Start"],
    ):
        subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)


def a_journal(root: Path) -> CallJournal:
    """Give the journal of the calls of ``root``, its user folder beside the project."""
    return CallJournal(root, home=root.parent / "home")


def a_credit(root: Path) -> CreditCheck:
    """Give a credit check whose folder is beside the project."""
    return CreditCheck(CreditPolicy(), folder=root.parent / "credits")


def a_throttle(root: Path, credit: CreditCheck) -> MachineThrottle:
    """Give a throttle whose folder is beside the project."""
    return MachineThrottle(None, str(root), credit=credit, folder=root.parent / "throttle")


def a_flow(
    root: Path,
    answer: Optional[str],
    facts: Optional[PhaseFacts] = None,
    raw: Optional[str] = None,
    writes: bool = False,
) -> Tuple[EfficiencyReportWriting, StandInAnalystAdapter, io.StringIO]:
    """Build the flow on a stand-in analyst and on the sample facts.

    The analyst answers ``answer`` as its report, or prints ``raw``, and fails when both are None.
    """
    a_harness(root)
    console, stream = a_console()
    tool = StandInAnalystAdapter(root.parent / f"{root.name}-prompts", answer, raw=raw, writes=writes)
    reader = a_reader(root, facts if facts is not None else sample_facts())
    credit = a_credit(root)
    flow = EfficiencyReportWriting(
        root,
        console=console,
        adapter=tool,
        reader=reader,
        journal=a_journal(root),
        throttle=a_throttle(root, credit),
        credit=credit,
    )
    return flow, tool, stream
