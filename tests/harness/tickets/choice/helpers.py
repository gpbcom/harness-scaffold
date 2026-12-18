from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.tickets.file_lock.helpers import write_plan_with_files
from tests.harness.tickets.helpers import APPROVED, DONE

WIDE = "T9.11"
FIRST = "T9.12"
SECOND = "T9.13"
THIRD = "T9.14"
GROUP = [WIDE, FIRST, SECOND, THIRD]
AREAS = {WIDE: "infra/helm", FIRST: "packs/countries", SECOND: "infra/terraform", THIRD: "tests/e2e"}
SHARED = {
    FIRST: "docs/technical/delivery/stages.md",
    SECOND: "docs/technical/delivery/images.md",
    THIRD: "docs/technical/delivery/charts.md",
}


def write_graph(base: Path, areas: Dict[str, str]) -> None:
    tickets: Dict[str, JsonTypes.Object] = {
        DONE: {"deps": [], "external": [], "area": "backend/sales", "size": "S"},
        **{ticket: {"deps": [], "external": [], "area": area, "size": "S"} for ticket, area in areas.items()},
    }
    (base / "graph.json").write_text(json.dumps({"tickets": tickets}), encoding="utf-8")


def write_wide_ticket_plans(base: Path, main: Path) -> None:
    """Four tickets of four areas: the first in roadmap order plans one file of each of the three others."""
    write_graph(base, AREAS)
    write_plan_with_files(main, WIDE, APPROVED, [f"infra/helm/{WIDE}.yaml", *SHARED.values()])
    for ticket, shared in SHARED.items():
        write_plan_with_files(main, ticket, APPROVED, [shared])
