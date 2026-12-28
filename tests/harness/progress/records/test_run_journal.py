from __future__ import annotations

# Standard library imports
import json
import time
from pathlib import Path
from typing import List

# First-party imports
from bootstrap_harness.reports.progress.live.run_journal import RunJournal

STARTED = {"type": "started", "key": "k1", "label": "probe", "phase": "Probe", "agentId": "a1"}
MOMENT = time.mktime((2026, 11, 28, 10, 4, 5, 0, 0, -1))
STAMP = "2026-11-28T10:04:05"


def a_run(base: Path, lines: List[str]) -> Path:
    run = base / "wf_probe"
    run.mkdir()
    (run / "journal.jsonl").write_text("".join(line + "\n" for line in lines), encoding="utf-8")
    return run


class TestRunJournal:
    def test_a_stop_is_one_json_line_with_its_time_and_reason(self, tmp_path: Path) -> None:
        run = a_run(tmp_path, [json.dumps(STARTED)])
        RunJournal().record_stop(run, "person stopped it", MOMENT)
        last = (run / "journal.jsonl").read_text(encoding="utf-8").splitlines()[-1]
        assert json.loads(last) == {"type": RunJournal.HAND_STOP_TYPE, "at": STAMP, "reason": "person stopped it"}

    def test_the_hand_stop_type_is_stopped_by_hand(self) -> None:
        assert RunJournal.HAND_STOP_TYPE == "stopped-by-hand"

    def test_the_default_reason_is_used_without_one(self, tmp_path: Path) -> None:
        run = a_run(tmp_path, [])
        RunJournal().record_stop(run, at=MOMENT)
        line = json.loads((run / "journal.jsonl").read_text(encoding="utf-8").splitlines()[-1])
        assert line["reason"] == RunJournal.DEFAULT_REASON

    def test_the_first_record_returns_true_and_adds_exactly_one_line(self, tmp_path: Path) -> None:
        run = a_run(tmp_path, [json.dumps(STARTED)])
        assert RunJournal().record_stop(run, "x", MOMENT) is True
        assert len((run / "journal.jsonl").read_text(encoding="utf-8").splitlines()) == 2

    def test_a_second_record_returns_false_and_leaves_the_file_unchanged(self, tmp_path: Path) -> None:
        run = a_run(tmp_path, [json.dumps(STARTED)])
        journal = RunJournal()
        journal.record_stop(run, "x", MOMENT)
        before = (run / "journal.jsonl").read_bytes()
        assert journal.record_stop(run, "again", MOMENT + 60) is False
        assert (run / "journal.jsonl").read_bytes() == before

    def test_a_run_is_stopped_by_hand_only_after_the_record(self, tmp_path: Path) -> None:
        run = a_run(tmp_path, [json.dumps(STARTED)])
        journal = RunJournal()
        assert journal.stopped_by_hand(run) is False
        journal.record_stop(run, "x", MOMENT)
        assert journal.stopped_by_hand(run) is True

    def test_a_run_resumed_after_its_stop_is_no_longer_stopped_and_its_next_stop_is_recorded(
        self, tmp_path: Path
    ) -> None:
        run = a_run(tmp_path, [json.dumps(STARTED)])
        journal = RunJournal()
        journal.record_stop(run, "first pause", MOMENT)
        with (run / "journal.jsonl").open("a", encoding="utf-8") as lines:
            lines.write(json.dumps(STARTED) + "\n")
        assert journal.stopped_by_hand(run) is False
        assert journal.record_stop(run, "second pause", MOMENT + 60) is True
        assert journal.stopped_by_hand(run) is True

    def test_a_run_without_a_journal_is_not_stopped_by_hand(self, tmp_path: Path) -> None:
        assert RunJournal().stopped_by_hand(tmp_path) is False

    def test_the_lines_already_in_the_journal_are_kept(self, tmp_path: Path) -> None:
        earlier = [json.dumps(STARTED), json.dumps({"type": "returned", "key": "k1"})]
        run = a_run(tmp_path, earlier)
        RunJournal().record_stop(run, "x", MOMENT)
        assert (run / "journal.jsonl").read_text(encoding="utf-8").splitlines()[:2] == earlier
