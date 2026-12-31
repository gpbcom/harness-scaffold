from __future__ import annotations

import json
import logging
from datetime import UTC, datetime
from pathlib import Path

import pytest

from hscaffold.engine.orchestrator.notify.exception import SENotifyLedgerUnreadableError
from hscaffold.engine.orchestrator.notify.ledger.ledger import NotifyLedgerFile
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.engine.orchestrator.notify.ledger.ledger import NotifyLedger
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification


class TestNotifyLedgerFile:
    def a_ledger(self) -> NotifyLedger:
        notification = Notification(
            id="cccccccccccccccc",
            event=NotifyEvent.RUN_FAILED,
            project="demo",
            ticket="T9.30",
            pull_request=12,
            summary="The run of T9.30 failed.",
            time=datetime(2030, 1, 1, 12, 0, 0, tzinfo=UTC),
        )
        return NotifyLedger(sent=["aaaaaaaaaaaaaaaa"], dropped=["bbbbbbbbbbbbbbbb"], retry=[notification])

    def a_root(self, tmp_path: Path) -> Path:
        (tmp_path / ".git").mkdir()
        return tmp_path

    def test_the_path_is_under_the_git_folder(self, tmp_path: Path) -> None:
        root = self.a_root(tmp_path)

        assert NotifyLedgerFile(root).path() == root / ".git" / "hscaffold" / "notify" / "sent.json"

    @pytest.mark.parametrize("relative", [False, True])
    def test_the_path_is_under_the_folder_a_git_file_names(self, tmp_path: Path, relative: bool) -> None:
        git_folder = tmp_path / "main" / ".git" / "worktrees" / "ticket"
        git_folder.mkdir(parents=True)
        root = tmp_path / "ticket"
        root.mkdir()
        named = "../main/.git/worktrees/ticket" if relative else str(git_folder)
        (root / ".git").write_text(f"gitdir: {named}\n", encoding="utf-8")

        path = NotifyLedgerFile(root).path()

        assert path.resolve() == git_folder.resolve() / "hscaffold" / "notify" / "sent.json"

    def test_a_missing_file_reads_as_an_empty_ledger(self, tmp_path: Path) -> None:
        ledger_file = NotifyLedgerFile(self.a_root(tmp_path))

        assert ledger_file.read() == NotifyLedger()
        assert not ledger_file.path().exists()

    def test_a_written_ledger_reads_back(self, tmp_path: Path) -> None:
        ledger_file = NotifyLedgerFile(self.a_root(tmp_path))
        ledger = self.a_ledger()

        ledger_file.write(ledger)

        assert ledger_file.read() == ledger
        written = json.loads(ledger_file.path().read_text(encoding="utf-8"))
        assert written["retry"][0]["pull-request"] == 12

    @pytest.mark.parametrize("content", ["{not json", "[]", '{"sent": ["short"]}', '{"unknown": []}'])
    def test_an_unreadable_file_is_refused_and_logged(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, content: str
    ) -> None:
        ledger_file = NotifyLedgerFile(self.a_root(tmp_path))
        ledger_file.path().parent.mkdir(parents=True)
        ledger_file.path().write_text(content, encoding="utf-8")

        with caplog.at_level(logging.ERROR), pytest.raises(SENotifyLedgerUnreadableError):
            ledger_file.read()

        assert [record for record in caplog.records if record.levelno == logging.ERROR]
