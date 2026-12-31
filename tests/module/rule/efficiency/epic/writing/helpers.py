from __future__ import annotations

import io
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from pydantic import JsonValue

from hscaffold.model.module.rule.efficiency.epic.epic import EpicFacts
from hscaffold.module.rule.efficiency.epic.fact.fact import EpicFactsReader
from hscaffold.module.rule.efficiency.epic.writing.writing import EpicReportWriting
from hscaffold.module.rule.efficiency.writing.writing import EfficiencyReportWriting
from tests.module.rule.efficiency.writing.helpers import (
    a_console,
    a_credit,
    a_harness,
    a_journal,
    a_throttle,
)
from tests.module.rule.efficiency.writing.stand_in_analyst import StandInAnalystAdapter

PREVIOUS_MARKER = "PREVIOUS-EPIC-REPORT-MARKER"
PHASE_MARKER = "PHASE-REPORT-MARKER"
PRIORITIES = ["before-next-phase", "during-phase", "when-convenient"]
PREVIOUS_LEVER = "LV-E3.1-01"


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


def sample_facts(epic: str = "E3.2", last_done: bool = True) -> EpicFacts:
    """Give the facts of three tickets of ``epic``, the last one not done when ``last_done`` is False.

    Totals: 9 calls, 3600 s of agent time, 3 events and 3800 tokens.
    """
    tickets: List[JsonValue] = [
        a_ticket("T3.01", True, 2, 600, {"implementer": {"big-model": 1000}}, 2),
        a_ticket("T3.02", True, 3, 1200, {"implementer": {"big-model": 2000}, "reviewer": {"big-model": 500}}, 1),
        a_ticket("T3.03", last_done, 4, 1800, {"reviewer": {"mid-model": 300}}, 0),
    ]
    return EpicFacts.model_validate({"epic": epic, "tickets": tickets, "host-available": False})


def valid_report(epic: str = "E3.2", cites: Optional[str] = None) -> str:
    """Give a report of ``sample_facts`` that the check accepts, citing ``cites`` in a lever's evidence if given."""
    evidence = f"Follows {cites}, 9 calls in 3 tickets" if cites else "9 calls in 3 tickets"
    return f"""\
# Efficiency report of {epic}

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
| LV-{epic}-01 | {evidence} | Fewer calls | S | TKT-4 | before-next-phase |
| LV-{epic}-02 | 3800 tokens | Fewer tokens | M | `src/hscaffold/` | when-convenient |

## Sources

`docs/tickets/T3.01/PROGRESS.md` and REQ-T06-07.
"""


def previous_report() -> str:
    """Give the text of the report of E3.1, with its lever ``LV-E3.1-01`` and a marker."""
    return f"""\
# Efficiency report of E3.1

{PREVIOUS_MARKER}.

## Levers

| Lever | Evidence | Expected gain | Cost | Rule or file | Priority |
| --- | --- | --- | --- | --- | --- |
| {PREVIOUS_LEVER} | 4 calls | Fewer calls | S | TKT-4 | before-next-phase |
"""


def a_reader(root: Path, facts: EpicFacts, previous: Optional[str] = "E3.1") -> EpicFactsReader:
    """Build a reader that gives ``facts`` and ``previous`` without reading the repository."""

    class StandInEpicFactsReader(EpicFactsReader):
        """An epic facts reader that answers the facts and the previous epic it was built with."""

        def previous(self, epic: str) -> Optional[str]:
            return previous

        async def read_epic(self, epic: str) -> EpicFacts:
            return facts

    return StandInEpicFactsReader(root)


def a_flow(
    root: Path, answer: Optional[str], facts: Optional[EpicFacts] = None, previous: Optional[str] = "E3.1"
) -> Tuple[EpicReportWriting, StandInAnalystAdapter, io.StringIO, List[str]]:
    """Build the flow on a stand-in analyst that gives ``answer`` (a failure when None) and on the sample facts.

    The last item lists the prompts that reached ``EfficiencyReportWriting.analyse``.
    """
    a_harness(root)
    console, stream = a_console()
    tool = StandInAnalystAdapter(root.parent / f"{root.name}-prompts", answer)
    reader = a_reader(root, facts if facts is not None else sample_facts(), previous)
    analysed: List[str] = []

    class RecordingWriting(EfficiencyReportWriting):
        """The phase writing flow, which notes each prompt given to ``analyse``."""

        async def analyse(self, prompt: str) -> str:
            analysed.append(prompt)
            return await super().analyse(prompt)

    credit = a_credit(root)
    writing = RecordingWriting(
        root,
        console=console,
        adapter=tool,
        reader=reader,
        journal=a_journal(root),
        throttle=a_throttle(root, credit),
        credit=credit,
    )
    flow = EpicReportWriting(root, console=console, adapter=tool, reader=reader, writing=writing)
    return flow, tool, stream, analysed
