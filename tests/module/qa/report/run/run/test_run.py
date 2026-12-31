from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.extension.adapter.pm.none.none import NoToolAdapter
from hscaffold.model.module.qa.enums import ReleaseStatus
from hscaffold.module.qa.report.exception import SEReportVerdictUnreadable
from hscaffold.module.qa.report.run import run as run_module
from hscaffold.module.qa.report.run.run import QaReportRun
from tests.module.qa.bug.stand_in_tool import StandInTool


class TestQaReportRun:
    def test_the_report_run_hands_nothing_to_a_thread(self) -> None:
        source = Path(run_module.__file__).read_text(encoding="utf-8")

        assert "to_thread" not in source

    def test_the_text_holds_every_section_of_the_report(
        self, folder: Path, ledger_folder: Path, findings: List[Dict[str, JsonValue]]
    ) -> None:
        run = QaReportRun(folder, ledger_folder, findings)

        asyncio.run(run.execute())

        for part in (
            "Release status:",
            "Personas",
            "Findings",
            "Coverage",
            "Filed through",
            "replay:",
            "Cost by stage",
            "Full report:",
        ):
            assert part in run.text

    def test_report_md_holds_the_text_and_a_final_newline(
        self, folder: Path, ledger_folder: Path, findings: List[Dict[str, JsonValue]]
    ) -> None:
        run = QaReportRun(folder, ledger_folder, findings)

        asyncio.run(run.execute())

        assert run.report_path == folder / "REPORT.md"
        assert (folder / "REPORT.md").read_text(encoding="utf-8") == run.text + "\n"

    def test_with_no_adapter_the_items_are_in_the_file_sink(
        self, folder: Path, ledger_folder: Path, findings: List[Dict[str, JsonValue]]
    ) -> None:
        run = QaReportRun(folder, ledger_folder, findings)

        asyncio.run(run.execute())

        assert len(list((folder / "sink").glob("*.md"))) == len(findings)
        assert "Filed through file sink" in run.text

    def test_with_the_no_tool_adapter_the_items_are_in_the_file_sink(
        self, folder: Path, ledger_folder: Path, findings: List[Dict[str, JsonValue]]
    ) -> None:
        run = QaReportRun(folder, ledger_folder, findings, adapter=NoToolAdapter())

        asyncio.run(run.execute())

        assert len(list((folder / "sink").glob("*.md"))) == len(findings)
        assert "Filed through file sink" in run.text

    def test_each_bug_is_filed_once_with_a_tool(
        self, folder: Path, ledger_folder: Path, findings: List[Dict[str, JsonValue]]
    ) -> None:
        tool = StandInTool()
        run = QaReportRun(folder, ledger_folder, findings, adapter=tool)

        asyncio.run(run.execute())

        assert len(tool.filed) == len(findings)
        assert run.summary is not None
        assert run.summary.filed_count == len(findings)
        assert "Filed through Stand-in tool" in run.text

    def test_a_dry_run_never_calls_the_tool_and_uses_the_file_sink(
        self, folder: Path, ledger_folder: Path, findings: List[Dict[str, JsonValue]]
    ) -> None:
        tool = StandInTool()
        run = QaReportRun(folder, ledger_folder, findings, adapter=tool, dry_run=True)

        asyncio.run(run.execute())

        assert tool.filed == []
        assert (folder / "sink").is_dir()

    def test_an_aborted_verdict_files_nothing(
        self, aborted_folder: Path, ledger_folder: Path, findings: List[Dict[str, JsonValue]]
    ) -> None:
        tool = StandInTool()
        run = QaReportRun(aborted_folder, ledger_folder, findings, adapter=tool)

        asyncio.run(run.execute())

        assert tool.filed == []
        assert run.summary is None
        assert run.verdict is not None
        assert run.verdict.release_status is ReleaseStatus.ABORTED
        assert "No finding is listed." in run.text

    def test_a_missing_verdict_file_is_refused_and_close_is_safe(self, tmp_path: Path) -> None:
        run = QaReportRun(tmp_path / "nothing", tmp_path / "ledger", [])

        with pytest.raises(SEReportVerdictUnreadable):
            asyncio.run(run.initialize())
        asyncio.run(run.close())

        assert run.verdict is None

    def test_a_malformed_verdict_file_is_refused_and_close_is_safe(self, tmp_path: Path) -> None:
        (tmp_path / "verdicts.json").write_text("not json", encoding="utf-8")
        run = QaReportRun(tmp_path, tmp_path / "ledger", [])

        with pytest.raises(SEReportVerdictUnreadable):
            asyncio.run(run.execute())

        assert run.summary is None
