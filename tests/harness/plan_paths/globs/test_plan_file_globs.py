from __future__ import annotations

import json
from pathlib import Path
from typing import List

import pytest

from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.paths.plan_file_globs import PlanFileGlobs

READINGS = json.loads((Path(__file__).parent / "glob-readings.json").read_text(encoding="utf-8"))


class TestPlanFileGlobs:
    @pytest.mark.parametrize("reading", READINGS["expansions"], ids=lambda reading: reading["entry"] or "empty")
    def test_an_entry_is_expanded_as_the_shared_readings_say(self, reading: JsonTypes.Object) -> None:
        assert PlanFileGlobs().expand(reading["entry"]) == reading["expanded"]

    @pytest.mark.parametrize(
        "reading", READINGS["coverings"], ids=lambda reading: f"{reading['entry']}|{reading['path']}"
    )
    def test_an_entry_covers_a_path_as_the_shared_readings_say(self, reading: JsonTypes.Object) -> None:
        assert PlanFileGlobs().covers(reading["entry"], reading["path"]) is reading["covers"]

    def test_owners_come_in_the_order_of_the_plan_each_once(self) -> None:
        tasks: List[JsonTypes.Object] = [
            {"id": "K02", "files": ["x/other.py"]},
            {"id": "K01", "files": ["t/a.py", "t/*.py"]},
            {"id": "K03", "files": ["t/"]},
        ]
        assert PlanFileGlobs().owners(tasks, "t/a.py") == ["K01", "K03"]

    def test_a_task_whose_files_is_not_a_list_is_skipped(self) -> None:
        tasks: List[JsonTypes.Object] = [{"id": "K01", "files": "t/a.py"}, {"id": "K02", "files": ["t/a.py"]}]
        assert PlanFileGlobs().owners(tasks, "t/a.py") == ["K02"]

    def test_an_item_that_is_not_a_string_is_skipped(self) -> None:
        tasks: List[JsonTypes.Object] = [{"id": "K01", "files": [3, None, "t/a.py"]}]
        assert PlanFileGlobs().owners(tasks, "t/a.py") == ["K01"]

    def test_a_path_with_no_owner_gives_an_empty_list(self) -> None:
        tasks: List[JsonTypes.Object] = [{"id": "K01", "files": ["t/a.py"]}]
        assert PlanFileGlobs().owners(tasks, "x/b.py") == []
