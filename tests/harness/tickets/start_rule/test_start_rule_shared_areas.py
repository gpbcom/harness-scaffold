from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import List, Set

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.tickets.start.start_rule import StartRule
from tests.harness.tickets.file_lock.helpers import HELM, PACKS, TICKETS, make_file_lock_repo
from tests.harness.tickets.helpers import APPROVED, lines, open_ticket, run, write_plan


class TestStartRuleSharedAreas:
    @pytest.mark.parametrize(
        ("mine", "theirs", "expected"),
        [
            ({"tests/extension/adapter/ai/gemini"}, {"tests/extension/adapter/ai/cursor"}, []),
            ({"src/hscaffold/extension/adapter/ai/gemini"}, {"src/hscaffold/extension/adapter/ai/antigravity"}, []),
            (
                {"tests/extension/adapter/ai"},
                {"tests/extension/adapter/ai/gemini"},
                ["tests/extension/adapter/ai/gemini"],
            ),
            (
                {"tests/extension/adapter/ai/gemini"},
                {"tests/extension/adapter/ai"},
                ["tests/extension/adapter/ai/gemini"],
            ),
            ({"backend/shared"}, {"backend/shared/erp-logging"}, ["backend/shared/erp-logging"]),
            ({"tests/extension/adapter/ai"}, {"tests/extension/adapter/aim"}, []),
            ({"docs"}, {"docs"}, ["docs"]),
            ({"*"}, {"docs"}, ["*", "docs"]),
        ],
    )
    def test_two_areas_overlap_when_one_is_the_other_or_a_folder_below_it(
        self, mine: Set[str], theirs: Set[str], expected: List[str]
    ) -> None:
        assert StartRule().shared_areas(mine, theirs) == expected

    @pytest.mark.parametrize("area", ["src/hscaffold/conf/app.yaml", "pyproject.toml"])
    def test_an_area_that_is_a_mergeable_file_does_not_lock(self, tmp_path: Path, area: str) -> None:
        main = make_file_lock_repo(tmp_path)
        tickets = {**TICKETS, HELM: {**TICKETS[HELM], "area": area}, PACKS: {**TICKETS[PACKS], "area": area}}
        (tmp_path / "graph.json").write_text(json.dumps({"tickets": tickets}), encoding="utf-8")
        write_plan(main, HELM, APPROVED)
        write_plan(main, PACKS, APPROVED)
        assert lines(run(main, "next", HELM, PACKS)) == [HELM, PACKS]
        open_ticket(main, HELM)
        result = run(main, "check", "--ticket", PACKS)
        assert result.returncode == 0, result.stdout

    def test_a_shared_folder_area_still_locks_and_is_the_only_one_named(self, tmp_path: Path) -> None:
        main = make_file_lock_repo(tmp_path)
        area = "pyproject.toml, src/hscaffold/conf/"
        tickets = {**TICKETS, HELM: {**TICKETS[HELM], "area": area}, PACKS: {**TICKETS[PACKS], "area": area}}
        (tmp_path / "graph.json").write_text(json.dumps({"tickets": tickets}), encoding="utf-8")
        write_plan(main, HELM, APPROVED)
        open_ticket(main, HELM)
        write_plan(main, PACKS, APPROVED)
        assert lines(run(main, "check", "--ticket", PACKS)) == [
            f"{HELM} is open in {main} and changes src/hscaffold/conf: wait for it (area lock)."
        ]
