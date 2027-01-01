"""``adopt`` refuses a guard test another open ticket holds as held by that ticket, never as a guard (L-221).

On 2027-01-01 T9.68's implementer K10 named ``tests/convention/scanner/field/test_model_dict.py``, a test T9.71 wrote
first, uncommitted in the shared checkout, for a scanner not written yet. ``adopt`` judged it a guard test before it
asked whether another open ticket held it, so the workflow stopped T9.68 for a plan change or a design change of its own
code, which it never needed. Now another ticket's hold is judged first: the path is refused with ``held`` true and its
holder as its owner, and ``guard`` false, so that the workflow drops the blocker and retries the task (TKT-16, TKT-19).
"""

from __future__ import annotations

from pathlib import Path
from typing import List

from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.ticket_tree.fixer_files.helpers import other_ticket_holds, plan_files, planned_repo, write
from tests.harness.ticket_tree.helpers import OTHER, run_json

HELD_TEST = "tests/convention/scanner/field/test_model_dict.py"
FREE_CONVENTION = "tests/convention/scanner/style/em_dash.py"


def refused(result: JsonTypes.Object) -> List[JsonTypes.Object]:
    entries = result["refused"]
    assert isinstance(entries, list)
    return [entry for entry in entries if isinstance(entry, dict)]


def adopt(main: Path, *paths: str) -> JsonTypes.Object:
    arguments = [argument for path in paths for argument in ("--path", path)]
    return run_json(main, "adopt", "--task", "K02", *arguments)


class TestTicketTreeAdoptHeld:
    def test_a_convention_test_another_open_ticket_holds_is_refused_as_held_with_its_holder_never_as_a_guard(
        self, tmp_path: Path
    ) -> None:
        main = planned_repo(tmp_path)
        other_ticket_holds(main, HELD_TEST)
        write(main, {HELD_TEST: "from tests.convention.scanner.field.model_dict import ModelDict\n"})
        result = adopt(main, HELD_TEST)
        assert result["adopted"] == []
        assert refused(result) == [
            {
                "file": HELD_TEST,
                "owner": OTHER,
                "reason": f"held by the open ticket {OTHER} (TKT-16)",
                "guard": False,
                "document": False,
                "behind": False,
                "tests_only": False,
                "held": True,
            }
        ]
        assert HELD_TEST not in plan_files(main, "K02")

    def test_a_convention_test_no_open_ticket_holds_is_still_refused_as_a_guard(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        other_ticket_holds(main, HELD_TEST)
        write(main, {FREE_CONVENTION: "class EmDash:\n    pass\n"})
        entries = refused(adopt(main, FREE_CONVENTION))
        assert [(e["file"], e["owner"], e["guard"], e["held"]) for e in entries] == [(FREE_CONVENTION, "", True, False)]
        assert str(entries[0]["reason"]).startswith("a convention test, which no task of the plan owns")
