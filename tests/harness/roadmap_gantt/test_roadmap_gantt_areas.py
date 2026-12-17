from __future__ import annotations

# Standard library imports
from typing import Dict, Set

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.gantt.areas.area_resolver import AreaResolver
from bootstrap_harness.reports.gantt.roadmap.roadmap_pages import RoadmapPages

KNOWN: Dict[str, JsonTypes.Object] = {
    "T1.01": {"area": "backend/customers"},
    "T1.02": {"area": "frontend/backoffice"},
    "T1.03": {"area": "frontend/portals/supplier"},
}


class TestRoadmapGanttAreas:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("backend/models", {"backend/models"}),
            ("backend/shared/erp-logging", {"backend/shared/erp-logging"}),
            ("backend/customers/src", {"backend/customers"}),
            ("frontend/backoffice/e2e", {"frontend/backoffice"}),
            ("frontend/portals/customer", {"frontend/portals/customer"}),
            ("frontend/packages/ui", {"frontend/packages/ui"}),
            ("frontend/mobile", {"frontend/mobile"}),
            ("plugins/shopify", {"plugins/shopify"}),
            ("sdk", {"sdk"}),
            ("infra/helm, infra/terraform", {"infra/helm", "infra/terraform"}),
            ("packs/countries", {"packs/countries"}),
            ("tests/convention", {"tests/convention"}),
            ("tests/extension/adapter/ai/gemini/", {"tests/extension/adapter/ai/gemini"}),
            ("tests/extension/adapter/ai/", {"tests/extension/adapter/ai"}),
            (
                "src/hscaffold/extension/adapter/ai/cursor/, tests/extension/adapter/ai/cursor/",
                {"src/hscaffold/extension/adapter/ai/cursor", "tests/extension/adapter/ai/cursor"},
            ),
            ("`.claude/`, `.github/`", {".claude", ".github"}),
            ("docs/technical", {"docs"}),
        ],
    )
    def test_a_layout_folder_is_its_own_area(self, text: str, expected: Set[str]) -> None:
        assert AreaResolver().areas(text, {}) == expected

    @pytest.mark.parametrize(
        "old",
        ["apps/gateway", "libs/x", "rust/erp-core", "services/gateway", "frontends/x", "qa/e2e", "backend/README.md"],
    )
    def test_a_folder_outside_the_layout_locks_every_area(self, old: str) -> None:
        assert AreaResolver().areas(old, {}) == {"*"}

    def test_an_area_under_the_old_services_folder_is_no_service(self) -> None:
        assert "backend/services/x" not in AreaResolver().areas("backend/services/x", {})

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("customers", {"backend/customers"}),
            ("the Backoffice and the customers service", {"frontend/backoffice", "backend/customers"}),
            ("supplier portal", {"frontend/portals/supplier"}),
            ("any service or app", {"*"}),
        ],
    )
    def test_a_service_or_front_end_the_graph_names_is_known_by_its_bare_name(
        self, text: str, expected: Set[str]
    ) -> None:
        resolver = AreaResolver()
        assert resolver.areas(text, resolver.known_folders(KNOWN)) == expected

    def test_the_phase_colours_cycle_past_the_palette(self) -> None:
        pages = RoadmapPages()
        assert pages.phase_colour(0) == pages.phase_colour(len(pages.PHASE_COLOURS))
        assert len({pages.phase_colour(number) for number in range(11)}) == 11
