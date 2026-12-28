"""The start rule locks the paths a ticket's graph entry names, no wider (D48).

``AreaResolver.areas`` widened ``.claude/scripts/bootstrap_harness/throttle/`` to ``.claude``: every harness ticket of
E3.4 waited for the one running, and T5.02 and T5.03 waited for T5.01, though their paths never meet.

A file at the repository root (``mkdocs.yml``, ``README.md``) made the whole list fall back to ``areas``: T9.10 got
``.github`` and ``docs`` and waited for T9.08 (``docs/manual/``), and T9.11 did not lock ``README.md`` at all.
"""

from __future__ import annotations

# Standard library imports
from typing import Dict, List, Set

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.gantt.areas.area_resolver import AreaResolver
from bootstrap_harness.tickets.start.start_rule import StartRule
from bootstrap_harness.tickets.start.ticket_graph_file import TicketGraphFile

TICKETS: Dict[str, JsonTypes.Object] = {
    "T9.01": {"area": ".claude/workflows/ticket-run.js, .claude/scripts/bootstrap_harness/team/, tests/harness/team/"},
    "T9.02": {"area": ".claude/scripts/bootstrap_harness/throttle/, tests/harness/throttle/"},
    "T9.03": {"area": ".claude/workflows/, tests/harness/workflows/"},
    "T9.04": {
        "area": "src/hscaffold/engine/orchestrator/graphs/, src/hscaffold/command/rule.py, "
        "tests/engine/orchestrator/graphs/"
    },
    "T9.05": {
        "area": "src/hscaffold/engine/orchestrator/worktrees/, src/hscaffold/command/, "
        "tests/engine/orchestrator/worktrees/"
    },
    "T9.06": {"area": "the Backoffice and the customers service"},
    "T9.07": {"area": "mkdocs.yml, docs/index.md"},
    "T9.08": {"area": "docs/manual/"},
    "T9.09": {"area": "README.md"},
    "T9.11": {"area": "README.md, assets/"},
}


class TestStartRulePreciseAreas:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            (
                ".claude/scripts/bootstrap_harness/throttle/, tests/harness/throttle/",
                {".claude/scripts/bootstrap_harness/throttle", "tests/harness/throttle"},
            ),
            ("`docs/specs/_templates/`, ./tests/module/specs/", {"docs/specs/_templates", "tests/module/specs"}),
            ("src/hscaffold/command/rule.py", {"src/hscaffold/command/rule.py"}),
            (".claude, tests/harness", {".claude", "tests/harness"}),
            ("backend/README.md", {"*"}),
            ("the harness, tests/harness", {"tests/harness"}),
            (
                "mkdocs.yml, docs/index.md, .github/workflows/docs-site.yml, .github/workflows/release.yml",
                {"mkdocs.yml", "docs/index.md", ".github/workflows/docs-site.yml", ".github/workflows/release.yml"},
            ),
            ("README.md, assets/", {"README.md", "assets"}),
            ("CHANGELOG.md, docs/releases/", {"CHANGELOG.md", "docs/releases"}),
            ("README.md", {"README.md"}),
        ],
    )
    def test_a_list_of_paths_is_kept_as_written(self, text: str, expected: Set[str]) -> None:
        assert AreaResolver().precise_areas(text, {}) == expected

    @pytest.mark.parametrize(
        ("mine", "theirs", "expected"),
        [
            ("T9.01", "T9.02", []),
            ("T9.01", "T9.03", [".claude/workflows/ticket-run.js"]),
            ("T9.04", "T9.05", ["src/hscaffold/command/rule.py"]),
            ("T9.07", "T9.08", []),
            ("T9.09", "T9.11", ["README.md"]),
        ],
    )
    def test_two_tickets_share_an_area_only_where_their_paths_meet(
        self, mine: str, theirs: str, expected: List[str]
    ) -> None:
        graph = TicketGraphFile()
        rule = StartRule(graph_file=graph)
        assert rule.shared_areas(graph.area_of(TICKETS, mine), graph.area_of(TICKETS, theirs)) == expected

    def test_an_area_written_in_words_keeps_the_layout_folders(self) -> None:
        known = {"backoffice": "frontend/backoffice", "customers": "backend/customers"}
        assert AreaResolver().precise_areas(str(TICKETS["T9.06"]["area"]), known) == {
            "frontend/backoffice",
            "backend/customers",
        }

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("README.md, the harness", {"*"}),
            ("qa/", {"*"}),
            ("qa", {"*"}),
            ("README.md, qa/", {"*"}),
        ],
    )
    def test_a_word_or_a_root_folder_outside_the_layout_still_falls_back(self, text: str, expected: Set[str]) -> None:
        assert AreaResolver().precise_areas(text, {}) == expected
