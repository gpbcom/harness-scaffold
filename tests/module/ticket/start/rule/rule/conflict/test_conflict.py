from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from tests.module.ticket.start.rule.rule.helpers import OTHER, THIRD, TICKET, a_repository, a_row, a_rule, write_plan


class TestStartRuleConflicts:
    def _project(self, folder: Path, plans: Dict[str, List[str]]) -> Path:
        root = a_repository(folder / "project", ["python"])
        for ticket, files in plans.items():
            write_plan(root, ticket, files)
        return root

    def test_the_paths_of_a_row_are_its_plan_files_and_its_areas(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, {TICKET: ["src/b.py", "src/a.py"]})
        row = a_row(TICKET).model_copy(update={"where": "`docs/` and `src/a.py`"})

        assert a_rule(root, ["python"]).paths(row) == ["docs/", "src/a.py", "src/b.py"]

    @pytest.mark.parametrize(
        ("plans", "expected"),
        [
            (
                {TICKET: ["src/a.py", "src/b.py"], OTHER: ["src/a.py"], THIRD: ["src/b.py"]},
                [(TICKET, OTHER), (TICKET, THIRD)],
            ),
            ({TICKET: ["src/a.py"], OTHER: ["src/b.py"], THIRD: ["src/c.py"]}, []),
            ({TICKET: ["README.md"], OTHER: ["README.md"]}, []),
        ],
        ids=["two-pairs", "files-of-their-own", "only-a-mergeable-file"],
    )
    def test_the_conflicts_are_the_pairs_of_tickets_sharing_a_blocking_path(
        self, tmp_path: Path, plans: Dict[str, List[str]], expected: List[Tuple[str, str]]
    ) -> None:
        root = self._project(tmp_path, plans)

        assert a_rule(root, ["python"]).conflicts([a_row(ticket) for ticket in plans]) == expected
