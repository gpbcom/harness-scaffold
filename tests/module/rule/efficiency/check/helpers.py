from __future__ import annotations

import io
from typing import List, Tuple

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.rule.efficiency.phase.phase import PhaseFacts
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader


class FixedFactsReader(PhaseFactsReader):
    def __init__(self, facts: PhaseFacts) -> None:
        self.facts = facts

    async def read(self, phase: str) -> PhaseFacts:
        return self.facts


def sample_facts() -> PhaseFacts:
    return PhaseFacts.model_validate(
        {
            "phase": "P3",
            "host-available": True,
            "tickets": [
                {
                    "ticket": "T3.01",
                    "done": True,
                    "calls": 10,
                    "agent-time-s": 3600,
                    "tokens": {"coder": {"sonnet": 1000}},
                    "events": ["started", "merged"],
                    "pull-request-open-s": 7200,
                },
                {
                    "ticket": "T3.02",
                    "done": True,
                    "calls": 20,
                    "agent-time-s": 1800,
                    "tokens": {"coder": {"sonnet": 500, "haiku": 200}},
                    "events": ["started"],
                    "pull-request-open-s": 600,
                },
                {
                    "ticket": "T3.03",
                    "done": True,
                    "calls": 5,
                    "agent-time-s": 120,
                    "tokens": {"reviewer": {"opus": 300}},
                    "events": [],
                    "pull-request-open-s": None,
                },
                {
                    "ticket": "T3.04",
                    "done": False,
                    "calls": 0,
                    "agent-time-s": None,
                    "tokens": None,
                    "events": [],
                    "pull-request-open-s": None,
                },
            ],
        }
    )


def valid_report() -> str:
    return "\n".join(
        [
            "# Efficiency report of P3",
            "",
            "> Written from the facts of 2026-12-03 at 10:30",
            "",
            "## At a glance",
            "",
            "4 tickets, 3 done, 35 calls.",
            "",
            "```mermaid",
            "pie title Tokens by model",
            '    "sonnet" : 1500',
            '    "haiku" : 200',
            '    "opus" : 300',
            "```",
            "",
            "## Time",
            "",
            "Agent time was 5520 s, 92 min, 1 h. The pull requests of T3.01 stayed open 7200 s.",
            "",
            "## Tokens",
            "",
            "In all, 2000 tokens, of which 1,500 for sonnet.",
            "",
            "## Rework",
            "",
            "Rework: not known.",
            "",
            "## Gaps",
            "",
            "Gaps: not known.",
            "",
            "## Person load",
            "",
            "Person load: not known.",
            "",
            "## Levers",
            "",
            "| ID | Evidence | Gain | Cost | Change | Priority |",
            "| --- | --- | --- | --- | --- | --- |",
            "| LV-P3-01 | T3.01 spent 3600 s waiting | 60 min | S | REQ-T06-07 | before-next-phase |",
            "| LV-P3-02 | T3.02 made 20 calls | 30 min | M | `src/hscaffold/` | when-convenient |",
            "",
            "## Sources",
            "",
            "The progress files of [T3.01](docs/tickets/T3.01/PROGRESS.md), dated 2026-12-01.",
            "",
        ]
    )


def line_of(text: str, needle: str) -> int:
    for number, line in enumerate(text.split("\n"), start=1):
        if needle in line:
            return number
    raise AssertionError(needle)


def console() -> Tuple[TerminalConsole, io.StringIO]:
    stream = io.StringIO()
    probe = ModeProbe(
        environment={"NO_COLOR": "1", "COLUMNS": "200"}, stdout=stream, stdin=io.StringIO(""), non_interactive=True
    )
    return TerminalConsole(probe=probe), stream


def printed(stream: io.StringIO) -> List[str]:
    return [line.rstrip() for line in stream.getvalue().splitlines() if line.strip()]
