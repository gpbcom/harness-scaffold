from __future__ import annotations

from typing import Optional

from hscaffold.model.module.rule.efficiency.epic.epic import EpicFacts
from hscaffold.module.rule.efficiency.epic.fact.fact import EpicFactsReader
from tests.module.rule.efficiency.check.helpers import sample_facts


class FixedEpicFactsReader(EpicFactsReader):
    def __init__(self, facts: EpicFacts, previous: Optional[str] = None) -> None:
        self.facts = facts
        self.before = previous

    def previous(self, epic: str) -> Optional[str]:
        return self.before

    async def read_epic(self, epic: str) -> EpicFacts:
        return self.facts


def sample_epic_facts() -> EpicFacts:
    facts = sample_facts().model_dump(by_alias=True, mode="json")
    return EpicFacts.model_validate({"epic": "E3.1", "host-available": True, "tickets": facts["tickets"]})


def valid_epic_report() -> str:
    return "\n".join(
        [
            "# Efficiency report of E3.1",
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
            "| LV-E3.1-01 | T3.01 spent 3600 s waiting | 60 min | S | REQ-T06-07 | before-next-phase |",
            "| LV-E3.1-02 | T3.02 made 20 calls | 30 min | M | `src/hscaffold/` | when-convenient |",
            "",
            "## Sources",
            "",
            "The progress files of [T3.01](docs/tickets/T3.01/PROGRESS.md), dated 2026-12-01.",
            "",
        ]
    )


def previous_report(*ids: str) -> str:
    rows = [f"| {item} | evidence | 1 min | S | change | when-convenient |" for item in ids]
    return "\n".join(["## Levers", "", "| ID | Evidence | Gain | Cost | Change | Priority |", *rows, ""])
