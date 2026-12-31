from __future__ import annotations

import asyncio
import json
from pathlib import Path

import pytest

from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.filing.enums import SinkKind
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.module.qa.bug.exception import SEBugSinkUnwritable
from hscaffold.module.qa.bug.sink.file.file import FileBugSink
from hscaffold.module.qa.contract.contract import FleetContract


class TestFileBugSink:
    def _report(self) -> BugReport:
        return BugReport.model_validate(FleetContract(ContractName.BUG_REPORT).example())

    def test_it_is_the_file_sink(self, tmp_path: Path) -> None:
        sink = FileBugSink(tmp_path / "sink")
        assert sink.KIND is SinkKind.FILE
        assert sink.describe() == "file sink"

    def test_checking_does_nothing(self, tmp_path: Path) -> None:
        asyncio.run(FileBugSink(tmp_path / "sink").check())
        assert not (tmp_path / "sink").exists()

    def test_no_item_is_ever_closed(self, tmp_path: Path) -> None:
        assert asyncio.run(FileBugSink(tmp_path / "sink").closed("sink/anything.md")) is False

    def test_a_report_is_written_as_markdown(self, tmp_path: Path) -> None:
        report = self._report()
        folder = tmp_path / "sink"
        asyncio.run(FileBugSink(folder).file(report, "A title", "The body", [], {}))
        text = (folder / f"{report.fingerprint}.md").read_bytes()
        assert text == b"# A title\n\nThe body\n"

    def test_a_report_is_written_as_json(self, tmp_path: Path) -> None:
        report = self._report()
        folder = tmp_path / "sink"
        asyncio.run(FileBugSink(folder).file(report, "A title", "The body", [], {}))
        content = (folder / f"{report.fingerprint}.json").read_text(encoding="utf-8")
        assert json.loads(content)
        assert report.fingerprint in content

    def test_each_attachment_is_written_under_the_fingerprint(self, tmp_path: Path) -> None:
        report = self._report()
        folder = tmp_path / "sink"
        asyncio.run(FileBugSink(folder).file(report, "A title", "The body", [], {"shot.txt": "one", "log.txt": "two"}))
        assert (folder / report.fingerprint / "shot.txt").read_text(encoding="utf-8") == "one"
        assert (folder / report.fingerprint / "log.txt").read_text(encoding="utf-8") == "two"

    def test_the_reference_is_the_relative_path_of_the_markdown_file(self, tmp_path: Path) -> None:
        report = self._report()
        reference = asyncio.run(FileBugSink(tmp_path / "sink").file(report, "A title", "The body", [], {}))
        assert reference == f"sink/{report.fingerprint}.md"

    def test_a_second_call_leaves_the_bytes_unchanged(self, tmp_path: Path) -> None:
        report = self._report()
        folder = tmp_path / "sink"
        sink = FileBugSink(folder)
        asyncio.run(sink.file(report, "A title", "The body", [], {"shot.txt": "one"}))
        names = [f"{report.fingerprint}.md", f"{report.fingerprint}.json", f"{report.fingerprint}/shot.txt"]
        before = {name: (folder / name).read_bytes() for name in names}
        asyncio.run(sink.file(report, "A title", "The body", [], {"shot.txt": "one"}))
        assert {name: (folder / name).read_bytes() for name in names} == before

    def test_a_folder_that_is_a_file_is_unwritable(self, tmp_path: Path) -> None:
        blocker = tmp_path / "sink"
        blocker.write_text("not a folder", encoding="utf-8")
        with pytest.raises(SEBugSinkUnwritable):
            asyncio.run(FileBugSink(blocker).file(self._report(), "A title", "The body", [], {}))
