from __future__ import annotations

# Standard library imports
import json
import os
import re
import time
from pathlib import Path
from typing import List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes

SESSION = "session"


def a_run(
    config: Path,
    main: Path,
    run_id: str,
    agents: List[Tuple[str, str, bool]],
    age_s: float = 0,
    arguments: str = "",
    end: Optional[str] = None,
) -> Path:
    """Write one ``ticket-run`` as Claude Code keeps it: each agent is (label, phase, returned)."""
    session = config / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(main.resolve())) / SESSION
    (session / "workflows" / "scripts").mkdir(parents=True, exist_ok=True)
    (session / "workflows" / "scripts" / f"ticket-run-{run_id}.js").write_text("\n", encoding="utf-8")
    run = session / "subagents" / "workflows" / run_id
    run.mkdir(parents=True)
    events: List[JsonTypes.Object] = [{"type": "launched", "inputSha256": arguments}]
    for index, (label, phase, returned) in enumerate(agents):
        key = f"k{index}"
        events.append({"type": "started", "key": key, "label": label, "phase": phase})
        if returned:
            events.append({"type": "result", "key": key, "result": {}})
    if end:
        events.append({"type": end})
    journal = run / "journal.jsonl"
    journal.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
    moment = time.time() - age_s
    os.utime(journal, (moment, moment))
    return run
