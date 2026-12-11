from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

import pytest

from bootstrap_harness.team.team_record import TeamRecord

READINGS = Path(__file__).resolve().parents[2] / "plan_paths" / "globs" / "glob-readings.json"


class TestTeamRecordOwnerGlobs:
    def test_every_covering_of_the_shared_readings_gives_the_same_owner(self) -> None:
        readings = json.loads(READINGS.read_text(encoding="utf-8"))
        record = TeamRecord()
        mismatches: List[str] = []
        for covering in readings["coverings"]:
            owner = record.owner_of(covering["path"], {"role": [covering["entry"]]})
            expected = "role" if covering["covers"] else None
            if owner != expected:
                mismatches.append(f"{covering['entry']} on {covering['path']}: {owner!r}, expected {expected!r}")
        assert not mismatches, "; ".join(mismatches)

    def test_the_first_role_in_the_order_of_the_ownership_wins(self) -> None:
        ownership: Dict[str, List[str]] = {"first": ["t/**/*.py"], "second": ["t/x/y.py"]}
        assert TeamRecord().owner_of("t/x/y.py", ownership) == "first"

    @pytest.mark.parametrize(
        ("entry", "path", "owner"),
        [
            ("t/{a,b}.py", "t/b.py", "role"),
            ("t/{a,b}.py", "t/c.py", None),
            ("t/**/*.py", "t/x/y/z.py", "role"),
            ("t/**/*.py", "t/x/y/z.txt", None),
        ],
    )
    def test_brace_and_double_star_entries_are_read_as_globs(self, entry: str, path: str, owner: Optional[str]) -> None:
        assert TeamRecord().owner_of(path, {"role": [entry]}) == owner

    @pytest.mark.parametrize(
        ("entry", "path", "owner"),
        [
            ("src/pkg/", "src/pkg/a/b.py", "role"),
            ("src/pkg/a.py", "src/pkg/a.py", "role"),
            ("src/pkg/a.py", "src/pkg/b.py", None),
            ("src/pkg/", "src/other/b.py", None),
        ],
    )
    def test_todays_readings_are_unchanged(self, entry: str, path: str, owner: Optional[str]) -> None:
        assert TeamRecord().owner_of(path, {"role": [entry]}) == owner

    def test_an_unlisted_path_has_no_owner(self) -> None:
        assert TeamRecord().owner_of("elsewhere/a.py", {"role": ["src/"]}) is None
