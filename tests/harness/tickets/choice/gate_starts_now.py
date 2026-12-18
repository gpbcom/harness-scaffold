from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import List

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.progress.transcripts.transcript_reader import TranscriptReader


class GateStartsNow(TranscriptReader):
    """The reader of the 👥 Live runs section, at the moment a run's gate agent starts.

    A ``ticket-run`` just launched names no ticket in its journal until its first agent starts. This reader writes
    that agent's ``started`` event, labelled with the ticket, just before it reads a journal that holds none: the
    run starts while the report is written, as T9.14's and T3.32's did at 16:53 on 2026-12-18.
    """

    def __init__(self, ticket: str) -> None:
        super().__init__()
        self.ticket = ticket

    def read_jsonl(self, path: Path) -> List[JsonTypes.Object]:
        if path.name == "journal.jsonl" and '"started"' not in path.read_text(encoding="utf-8"):
            event = {"type": "started", "key": "g1", "label": f"gate {self.ticket}", "phase": "Gate", "agentId": "a1"}
            with path.open("a", encoding="utf-8") as journal:
                journal.write(json.dumps(event) + "\n")
        return super().read_jsonl(path)
