from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from hscaffold.model.module.qa.bug.filing.enums import FilingStatus
from hscaffold.module.qa.report.run.run import QaReportRun
from tests.module.qa.bug.stand_in_tool import StandInTool


class TestRepeat:
    def test_two_runs_on_the_same_inputs_file_each_fingerprint_once(
        self, folder: Path, ledger_folder: Path, findings: List[Dict[str, JsonValue]]
    ) -> None:
        tool = StandInTool()
        first = QaReportRun(folder, ledger_folder, findings, adapter=tool)
        second = QaReportRun(folder, ledger_folder, findings, adapter=tool)

        asyncio.run(first.execute())
        asyncio.run(second.execute())

        fingerprints = [filed[3] for filed in tool.filed]
        assert len(fingerprints) == len(set(fingerprints)) == len(findings)

    def test_the_second_summary_sees_every_bug_again(
        self, folder: Path, ledger_folder: Path, findings: List[Dict[str, JsonValue]]
    ) -> None:
        tool = StandInTool()
        first = QaReportRun(folder, ledger_folder, findings, adapter=tool)
        second = QaReportRun(folder, ledger_folder, findings, adapter=tool)

        asyncio.run(first.execute())
        asyncio.run(second.execute())

        assert second.summary is not None
        assert second.summary.filed_count == 0
        assert {entry.status for entry in second.summary.entries} == {FilingStatus.SEEN_AGAIN}

    def test_the_same_fingerprints_are_in_the_ledger_after_both_runs(
        self, folder: Path, ledger_folder: Path, findings: List[Dict[str, JsonValue]]
    ) -> None:
        tool = StandInTool()
        first = QaReportRun(folder, ledger_folder, findings, adapter=tool)
        second = QaReportRun(folder, ledger_folder, findings, adapter=tool)

        asyncio.run(first.execute())
        after_first = sorted(path.name for path in ledger_folder.glob("*.json"))
        asyncio.run(second.execute())

        assert after_first == sorted(path.name for path in ledger_folder.glob("*.json"))
        assert after_first == sorted(str(finding["fingerprint"]) + ".json" for finding in findings)
