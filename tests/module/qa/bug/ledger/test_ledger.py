from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.module.qa.bug.exception import SEBugLedgerUnreadable, SEBugLedgerUnwritable
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.contract.contract import FleetContract


class TestBugLedger:
    @staticmethod
    def _report() -> BugReport:
        return BugReport.model_validate(FleetContract(ContractName.BUG_REPORT).example())

    @staticmethod
    def _other() -> BugReport:
        return TestBugLedger._report().model_copy(
            update={"fingerprint": "bug-0000000000000001", "replay": "hscaffold qa replay bug-0000000000000001"}
        )

    def test_the_path_is_the_fingerprint_with_the_json_suffix_in_the_folder(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)

        assert ledger.path("bug-5c0d2f19a7e3b641") == tmp_path / "bug-5c0d2f19a7e3b641.json"

    def test_a_report_written_then_read_is_equal(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)
        report = self._report()

        ledger.write(report)

        assert ledger.read(report.fingerprint) == report

    def test_write_gives_the_path_of_the_file(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)
        report = self._report()

        assert ledger.write(report) == ledger.path(report.fingerprint)

    def test_write_creates_a_missing_folder(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path / "deep" / "ledger")

        path = ledger.write(self._report())

        assert path.is_file()

    def test_the_file_is_utf_8_json_with_sorted_keys_two_space_indentation_and_a_final_newline(
        self, tmp_path: Path
    ) -> None:
        ledger = BugLedger(tmp_path)
        report = self._report().model_copy(update={"actual": "Le bouton \u00e9choue"})

        data = ledger.write(report).read_bytes()

        text = data.decode("utf-8")
        parsed = json.loads(text)
        assert text == json.dumps(parsed, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
        assert "\u00e9" in text
        assert b"\r" not in data
        assert text.startswith('{\n  "actual"')

    def test_the_keys_are_the_kebab_case_names_of_the_contract(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)

        parsed = json.loads(ledger.write(self._report()).read_text(encoding="utf-8"))

        assert "spec-refs" in parsed
        assert "rule-refs" in parsed

    def test_dump_is_the_bytes_that_write_stores(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)
        report = self._report()

        assert ledger.write(report).read_bytes() == ledger.dump(report)

    def test_two_dumps_of_one_report_are_the_same_bytes(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)

        assert ledger.dump(self._report()) == ledger.dump(self._report())

    def test_a_second_write_of_the_same_report_leaves_the_file_untouched(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)
        report = self._report()
        path = ledger.write(report)
        os.utime(path, ns=(1_000_000_000, 1_000_000_000))
        before = path.stat().st_mtime_ns

        ledger.write(report)

        assert path.stat().st_mtime_ns == before

    def test_a_changed_report_rewrites_the_file(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)
        report = self._report()
        ledger.write(report)

        ledger.write(report.model_copy(update={"actual": "Something else happened"}))

        read = ledger.read(report.fingerprint)
        assert read is not None
        assert read.actual == "Something else happened"

    def test_an_unknown_fingerprint_reads_as_none(self, tmp_path: Path) -> None:
        assert BugLedger(tmp_path).read("bug-ffffffffffffffff") is None

    def test_a_file_that_is_not_json_is_unreadable(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)
        ledger.path("bug-5c0d2f19a7e3b641").write_text("{not json", encoding="utf-8")

        with pytest.raises(SEBugLedgerUnreadable):
            ledger.read("bug-5c0d2f19a7e3b641")

    def test_a_file_that_the_report_model_refuses_is_unreadable_and_the_message_hides_the_value(
        self, tmp_path: Path
    ) -> None:
        ledger = BugLedger(tmp_path)
        data = FleetContract(ContractName.BUG_REPORT).example().model_dump(mode="json", exclude_unset=True)
        data["kind"] = "zzz-refused-value"
        ledger.path("bug-5c0d2f19a7e3b641").write_text(json.dumps(data), encoding="utf-8")

        with pytest.raises(SEBugLedgerUnreadable) as caught:
            ledger.read("bug-5c0d2f19a7e3b641")

        assert "zzz-refused-value" not in str(caught.value)
        assert "bug-5c0d2f19a7e3b641.json" in str(caught.value)

    def test_read_all_is_sorted_by_fingerprint(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)
        ledger.write(self._report())
        ledger.write(self._other())

        fingerprints = [report.fingerprint for report in ledger.read_all()]

        assert fingerprints == ["bug-0000000000000001", "bug-5c0d2f19a7e3b641"]

    def test_read_all_gives_an_empty_list_for_a_missing_folder(self, tmp_path: Path) -> None:
        assert BugLedger(tmp_path / "missing").read_all() == []

    def test_read_all_ignores_files_that_are_not_json(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)
        ledger.write(self._report())
        (tmp_path / "notes.txt").write_text("a note", encoding="utf-8")

        assert len(ledger.read_all()) == 1

    def test_read_all_raises_for_an_unreadable_file(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)
        (tmp_path / "bug-0000000000000002.json").write_text("[", encoding="utf-8")

        with pytest.raises(SEBugLedgerUnreadable):
            ledger.read_all()

    def test_a_folder_that_is_a_file_is_unwritable(self, tmp_path: Path) -> None:
        folder = tmp_path / "ledger"
        folder.write_text("a file", encoding="utf-8")

        with pytest.raises(SEBugLedgerUnwritable):
            BugLedger(folder).write(self._report())
