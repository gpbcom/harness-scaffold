from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.module.qa.bug.exception import SEBugLedgerUnreadable
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.runner.commit.fingerprint.fingerprint import RunFingerprints

RUN_ID: str = "1.2.0-abcdef012345-a1"
OTHER_RUN_ID: str = "1.2.0-abcdef012345-a2"


def a_report(fingerprint: str, runs: List[str]) -> BugReport:
    document = FleetContract(ContractName.BUG_REPORT).example().model_dump(mode="json", exclude_unset=True)
    document["fingerprint"] = fingerprint
    document["replay"] = f"hscaffold qa replay {fingerprint}"
    document["occurrences"] = [{"run": run, "build": "build-7", "date": "2026-12-29"} for run in runs]
    return BugReport.model_validate(document)


class TestRunFingerprints:
    def test_only_the_reports_the_run_saw_are_listed_sorted(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)
        ledger.write(a_report("bug-ffffffffffffffff", [RUN_ID]))
        ledger.write(a_report("bug-0000000000000002", [OTHER_RUN_ID]))
        ledger.write(a_report("bug-0000000000000001", [OTHER_RUN_ID, RUN_ID]))

        fingerprints = RunFingerprints(ledger).of_run(RUN_ID)

        assert fingerprints == ["bug-0000000000000001", "bug-ffffffffffffffff"]

    def test_a_report_the_run_saw_twice_is_listed_once(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)
        ledger.write(a_report("bug-0000000000000001", [RUN_ID, RUN_ID]))

        assert RunFingerprints(ledger).of_run(RUN_ID) == ["bug-0000000000000001"]

    def test_a_run_that_saw_nothing_lists_nothing(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)
        ledger.write(a_report("bug-0000000000000001", [OTHER_RUN_ID]))

        assert RunFingerprints(ledger).of_run(RUN_ID) == []

    def test_an_empty_ledger_folder_lists_nothing(self, tmp_path: Path) -> None:
        assert RunFingerprints(BugLedger(tmp_path)).of_run(RUN_ID) == []

    def test_reading_twice_gives_the_same_list(self, tmp_path: Path) -> None:
        ledger = BugLedger(tmp_path)
        ledger.write(a_report("bug-0000000000000002", [RUN_ID]))
        ledger.write(a_report("bug-0000000000000001", [RUN_ID]))
        reader = RunFingerprints(ledger)

        assert reader.of_run(RUN_ID) == reader.of_run(RUN_ID)

    def test_an_unreadable_ledger_is_not_hidden(self, tmp_path: Path) -> None:
        (tmp_path / "bug-0000000000000001.json").write_text("{not json", encoding="utf-8")

        with pytest.raises(SEBugLedgerUnreadable):
            RunFingerprints(BugLedger(tmp_path)).of_run(RUN_ID)
