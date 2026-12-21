from __future__ import annotations

import json
from pathlib import Path
from threading import Barrier, Thread
from typing import List, Optional

import pytest

from hscaffold.model.module.qa.runner.enums import IncidentReason, RunStatus
from hscaffold.model.module.qa.runner.run.input.input import RunInput
from hscaffold.model.module.qa.runner.run.record.record import RunRecord
from hscaffold.module.qa.runner.exception import SEQaRunnerLedgerUnreadable
from hscaffold.module.qa.runner.run.key.key import RunKey
from hscaffold.module.qa.runner.run.ledger.ledger import RunLedger


def a_run_input() -> RunInput:
    return RunInput.model_validate(
        {
            "release": "1.0.0",
            "build": "build-1",
            "spec-checksum": "a" * 64,
            "fleet-version": "1.0",
            "seed": "seed-1",
        }
    )


class TestRunLedger:
    def test_the_first_claim_is_attempt_one_running_and_written(self, tmp_path: Path) -> None:
        ledger = RunLedger(tmp_path / "runs")
        record = ledger.claim(a_run_input(), degraded=False)
        assert record is not None
        assert record.attempt == 1
        assert record.status == RunStatus.RUNNING
        assert (tmp_path / "runs" / record.run_id / "run.json").is_file()

    def test_a_second_claim_while_running_gives_nothing(self, tmp_path: Path) -> None:
        ledger = RunLedger(tmp_path / "runs")
        assert ledger.claim(a_run_input(), degraded=False) is not None
        assert ledger.claim(a_run_input(), degraded=False) is None

    def test_a_completed_run_is_claimed_again_only_with_force(self, tmp_path: Path) -> None:
        ledger = RunLedger(tmp_path / "runs")
        first = ledger.claim(a_run_input(), degraded=False)
        assert first is not None
        ledger.write(first.model_copy(update={"status": RunStatus.COMPLETED}))
        assert ledger.claim(a_run_input(), degraded=False) is None
        forced = ledger.claim(a_run_input(), degraded=True, force=True)
        assert forced is not None
        assert forced.attempt == 2
        assert forced.degraded is True

    @pytest.mark.parametrize(
        ("status", "reason"),
        [
            (RunStatus.ABORTED_ISOLATION, IncidentReason.CANARY_FOUND),
            (RunStatus.ABORTED_ENV, None),
        ],
    )
    def test_an_aborted_run_is_started_again_at_the_next_attempt(
        self, tmp_path: Path, status: RunStatus, reason: Optional[IncidentReason]
    ) -> None:
        ledger = RunLedger(tmp_path / "runs")
        first = ledger.claim(a_run_input(), degraded=False)
        assert first is not None
        ledger.write(first.model_copy(update={"status": status, "reason": reason}))
        second = ledger.claim(a_run_input(), degraded=False)
        assert second is not None
        assert second.attempt == 2
        assert second.status == RunStatus.RUNNING

    def test_latest_returns_the_highest_attempt(self, tmp_path: Path) -> None:
        ledger = RunLedger(tmp_path / "runs")
        first = ledger.claim(a_run_input(), degraded=False)
        assert first is not None
        ledger.write(first.model_copy(update={"status": RunStatus.ABORTED_ENV}))
        second = ledger.claim(a_run_input(), degraded=False)
        assert second is not None
        latest = ledger.latest(first.run_key)
        assert latest is not None
        assert latest.attempt == 2
        assert ledger.latest("0" * 12) is None

    def test_a_corrupt_record_is_refused(self, tmp_path: Path) -> None:
        ledger = RunLedger(tmp_path / "runs")
        run_input = a_run_input()
        folder = tmp_path / "runs" / RunKey().run_id(run_input, 1)
        folder.mkdir(parents=True)
        (folder / "run.json").write_text("{not json", encoding="utf-8")
        with pytest.raises(SEQaRunnerLedgerUnreadable):
            ledger.claim(run_input, degraded=False)

    def test_a_record_the_model_refuses_is_unreadable(self, tmp_path: Path) -> None:
        ledger = RunLedger(tmp_path / "runs")
        folder = tmp_path / "runs" / "x"
        folder.mkdir(parents=True)
        (folder / "run.json").write_text(json.dumps({"attempt": 0}), encoding="utf-8")
        with pytest.raises(SEQaRunnerLedgerUnreadable):
            ledger.latest("0" * 12)

    def test_two_threads_claiming_one_input_make_one_record(self, tmp_path: Path) -> None:
        ledger = RunLedger(tmp_path / "runs")
        barrier = Barrier(2)
        results: List[Optional[RunRecord]] = []

        def claim() -> None:
            barrier.wait()
            results.append(ledger.claim(a_run_input(), degraded=False))

        threads = [Thread(target=claim) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        assert len([result for result in results if result is not None]) == 1
        assert len(list((tmp_path / "runs").glob("*/run.json"))) == 1
