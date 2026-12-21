from __future__ import annotations

from pathlib import Path

from hscaffold.model.module.qa.runner.enums import RunStatus
from hscaffold.module.qa.runner.run.ledger.ledger import RunLedger
from tests.e2e.qa.runner.run.helpers import a_run, a_sample, an_input, execute, run_folders


class TestRunIdentity:
    def test_the_same_input_delivered_twice_gives_one_run_folder_and_a_duplicate(self, tmp_path: Path) -> None:
        specs, _, _ = a_sample(tmp_path)
        run_input = an_input(specs)
        first = execute(a_run(tmp_path, run_input))
        second = execute(a_run(tmp_path, run_input))
        assert first.duplicate is False
        assert second.duplicate is True
        assert second.record == first.record
        assert len(run_folders(tmp_path)) == 1

    def test_a_record_left_running_makes_a_second_delivery_a_duplicate(self, tmp_path: Path) -> None:
        specs, _, runs = a_sample(tmp_path)
        run_input = an_input(specs)
        claimed = RunLedger(runs).claim(run_input, degraded=False, force=False)
        assert claimed is not None
        assert claimed.status is RunStatus.RUNNING
        run = execute(a_run(tmp_path, run_input))
        assert run.duplicate is True
        assert run.record == claimed
        assert len(run_folders(tmp_path)) == 1

    def test_force_after_completion_gives_attempt_two(self, tmp_path: Path) -> None:
        specs, _, _ = a_sample(tmp_path)
        run_input = an_input(specs)
        first = execute(a_run(tmp_path, run_input))
        second = execute(a_run(tmp_path, run_input, force=True))
        assert first.record is not None
        assert second.record is not None
        assert second.duplicate is False
        assert (first.record.attempt, second.record.attempt) == (1, 2)
        assert second.record.run_key == first.record.run_key
        assert second.record.run_id != first.record.run_id
        assert len(run_folders(tmp_path)) == 2

    def test_a_new_build_gives_a_new_run_key_and_a_full_run_at_attempt_one(self, tmp_path: Path) -> None:
        specs, _, _ = a_sample(tmp_path)
        first = execute(a_run(tmp_path, an_input(specs)))
        second = execute(a_run(tmp_path, an_input(specs, {"build": "build-101"})))
        assert first.record is not None
        assert second.record is not None
        assert second.duplicate is False
        assert second.record.run_key != first.record.run_key
        assert (second.record.attempt, second.record.status) == (1, RunStatus.COMPLETED)
        assert len(run_folders(tmp_path)) == 2
