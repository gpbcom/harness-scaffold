from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.checks.load.heavy_slots import HeavySlots
from bootstrap_harness.hooks.touched.builtin_checks import BuiltinChecks
from bootstrap_harness.hooks.touched.failure_classifier import FailureClassifier
from bootstrap_harness.hooks.touched.selection.check_planner import CheckPlanner
from bootstrap_harness.hooks.touched.selection.check_selectors import CheckSelectors
from bootstrap_harness.hooks.touched.slot.give_up_record import SlotGiveUpRecord
from bootstrap_harness.hooks.touched.touched_checks_runner import TouchedChecksRunner
from bootstrap_harness.hooks.touched.touched_scripts import TouchedScripts
from bootstrap_harness.hooks.touched.worker_changes import WorkerChanges
from bootstrap_harness.record.wait_log import WaitLog
from tests.harness.check_touched.helpers import (
    TICKET,
    add_worktree,
    catalogue_text,
    echo_rule,
    git_dir,
    make_repo,
    write,
)


def give_up(tmp_path: Path, ticket: str, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Run the hook's checks of a worker while every heavy-work slot is held, and return the main checkout."""
    monkeypatch.delenv(HeavySlots.HELD_ENV, raising=False)
    main = make_repo(tmp_path, catalogue_text([echo_rule()]))
    worker = add_worktree(main, tmp_path)
    write(worker, {"new.txt": "new\n"})
    state = git_dir(worker)
    if ticket:
        (state / WorkerChanges.TICKET_FILE).write_text(f"{ticket}\n", encoding="utf-8")
    notes: List[str] = []
    changes = WorkerChanges()
    planner = CheckPlanner(main / ".claude" / "hooks" / "layer-checks.json", CheckSelectors(notes))
    builtins = BuiltinChecks(TouchedScripts(main / ".claude" / "scripts", notes), changes, notes)
    slots = HeavySlots(folder=tmp_path / "slots", slots=1, poll_s=0.01)
    runner = TouchedChecksRunner(changes, planner, FailureClassifier(), builtins, notes, slots)
    runner.WAIT_LIMIT_S = 0  # type: ignore[misc]
    rules = list(planner.catalogue(worker)["rules"])  # type: ignore[call-overload]
    with HeavySlots(folder=tmp_path / "slots", slots=1).held(worker, "another"):
        monkeypatch.delenv(HeavySlots.HELD_ENV)
        assert runner.run_checks(worker, state, rules, ["new.txt"], None) == []
    assert "no heavy-work slot" in notes[-1]
    return main


class TestSlotGiveUp:
    def test_a_give_up_of_a_ticket_s_worker_is_an_event_of_the_ticket(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = give_up(tmp_path, TICKET, monkeypatch)
        progress = (main / "docs" / "tickets" / TICKET / "PROGRESS.md").read_text(encoding="utf-8")
        assert "| Hook gave up on a heavy-work slot after 0 s in worker | hook |" in progress

    def test_a_give_up_of_no_known_ticket_goes_to_the_collector_s_record(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = give_up(tmp_path, "", monkeypatch)
        path = SlotGiveUpRecord().log_path(main)
        assert path is not None
        assert [row["worktree"] for row in WaitLog(path).read()] == ["worker"]
