from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, Dict

from pydantic import JsonValue

from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.module.qa.bug.body.body import BugBody
from hscaffold.module.qa.bug.filing.filing import BugFiling
from hscaffold.module.qa.bug.redaction.redaction import SecretRedaction
from hscaffold.module.qa.bug.sink.file.file import FileBugSink
from hscaffold.module.qa.bug.sink.tool.tool import ToolBugSink
from tests.module.qa.bug.stand_in_tool import StandInTool


class TestSecret:
    TOKEN = "ghp_A1b2C3d4E5f6G7h8I9j0K1l2"

    def _plant(self, run_folder: Path) -> None:
        (run_folder / "evidence" / "trace.log").write_text(
            f"GET /orders/12\nAuthorization: Bearer {self.TOKEN}\nHTTP 200\n", encoding="utf-8"
        )

    def test_a_token_in_a_log_never_reaches_the_tool(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        run_folder: Path,
    ) -> None:
        self._plant(run_folder)
        tool = StandInTool()
        finding = make_finding("closed order accepts a line", evidence=["evidence/trace.log"])
        asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file([finding]))
        assert len(tool.filed) == 1
        for title, body, labels, _, _ in tool.filed:
            assert self.TOKEN not in title
            assert self.TOKEN not in body
            assert all(self.TOKEN not in label for label in labels)

    def test_a_token_in_a_log_never_reaches_the_file_sink(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        run_folder: Path,
        tmp_path: Path,
    ) -> None:
        self._plant(run_folder)
        folder = tmp_path / "sink"
        finding = make_finding("closed order accepts a line", evidence=["evidence/trace.log"])
        asyncio.run(filing(FileBugSink(folder)).file([finding]))
        files = [path for path in folder.rglob("*") if path.is_file()]
        copy = folder / str(finding["fingerprint"]) / "trace.log"
        assert files
        assert all(self.TOKEN not in path.read_text(encoding="utf-8") for path in files)
        assert copy.is_file()
        assert SecretRedaction.MASK in copy.read_text(encoding="utf-8")

    def test_a_picture_is_left_out_and_its_path_is_in_the_body(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        run_folder: Path,
        tmp_path: Path,
    ) -> None:
        (run_folder / "evidence" / "screen.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x01\x02\xff\xfe")
        tool = StandInTool()
        finding = make_finding("closed order accepts a line", evidence=["evidence/screen.png"])
        asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file([finding]))
        expected = BugBody().body(BugReport.model_validate(finding), ["evidence/screen.png"])
        assert tool.filed[0][1] == expected
        assert "evidence/screen.png" in tool.filed[0][1]

    def test_a_picture_is_never_copied_by_the_file_sink(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        run_folder: Path,
        tmp_path: Path,
    ) -> None:
        (run_folder / "evidence" / "screen.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x01\x02\xff\xfe")
        folder = tmp_path / "sink"
        finding = make_finding("closed order accepts a line", evidence=["evidence/screen.png"])
        asyncio.run(filing(FileBugSink(folder)).file([finding]))
        assert not [path for path in folder.rglob("screen.png")]
