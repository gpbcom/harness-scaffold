from __future__ import annotations

from pathlib import Path
from typing import Dict

from tests.e2e.inits.conftest import Answerer, Starter


class TestInitRefusals:
    def snapshot(self, folder: Path) -> Dict[str, bytes]:
        return {
            path.relative_to(folder).as_posix(): path.read_bytes() if path.is_file() else b""
            for path in sorted(folder.rglob("*"))
        }

    def test_answering_no_to_the_summary_writes_nothing(
        self, tmp_path: Path, start: Starter, answer_wizard: Answerer
    ) -> None:
        folder = tmp_path / "project"
        folder.mkdir()
        before = self.snapshot(folder)
        session = start(folder, "init")
        answer_wizard(session)
        session.send("n")
        code = session.wait(timeout_s=120)
        assert code == 0, session.output
        assert "Nothing was written." in session.output
        assert self.snapshot(folder) == before

    def test_ctrl_c_at_the_summary_cancels_with_exit_130_and_writes_nothing(
        self, tmp_path: Path, start: Starter, answer_wizard: Answerer
    ) -> None:
        folder = tmp_path / "project"
        folder.mkdir()
        before = self.snapshot(folder)
        session = start(folder, "init")
        answer_wizard(session)
        session.interrupt()
        code = session.wait(timeout_s=120)
        assert code == 130, session.output
        assert "Setup cancelled. Nothing was written." in session.output
        assert self.snapshot(folder) == before
