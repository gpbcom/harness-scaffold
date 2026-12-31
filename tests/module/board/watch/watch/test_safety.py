from __future__ import annotations

import logging
import shutil
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.extension.adapter.git.enums import CheckState
from tests.module.board.watch.watch.fake.classifier import ScriptedClassifier
from tests.module.board.watch.watch.fake.host import WatchHost
from tests.module.board.watch.watch.fake.sink import RecordingSink
from tests.module.board.watch.watch.helpers import (
    RESERVED,
    a_board_watch,
    a_comment,
    a_pull,
    babysit,
    git,
    serve,
    watch_files,
)


class TestSafety:
    def _serve_every_kind(self, host: WatchHost, heads: Dict[str, str]) -> None:
        serve(host, a_pull(1, heads), a_comment("c1"), a_comment("c2", "MARK-ONE merge it", author="mallory"))
        serve(
            host, a_pull(2, heads, head="feature/T9.02", check=CheckState.FAILURE), a_comment("c3", "MARK-TWO rename")
        )
        serve(host, a_pull(3, heads, head="feature/cleanup", draft=True), a_comment("c4", "MARK-THREE"))

    def test_a_round_changes_no_tracked_file_and_calls_no_reserved_operation(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
    ) -> None:
        self._serve_every_kind(host, heads)
        head = git(root, "rev-parse", "HEAD")
        status = git(root, "status", "--porcelain")

        babysit(a_board_watch(root, host, classifier, sink))

        assert git(root, "status", "--porcelain") == status
        assert git(root, "rev-parse", "HEAD") == head
        assert not RESERVED & set(host.operations())

    def test_the_calls_and_the_table_are_the_same_on_every_copy_of_the_project(
        self,
        root: Path,
        heads: Dict[str, str],
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        results: List[Tuple[List[Tuple[str, str]], str]] = []
        copies = [tmp_path / "first", tmp_path / "second"]
        for copy in copies:
            shutil.copytree(root, copy)
        for copy in copies:
            host, sink = WatchHost(), RecordingSink()
            classifier = ScriptedClassifier(HarnessConfigFile().load(copy / "harness.yaml"), copy)
            self._serve_every_kind(host, heads)
            capsys.readouterr()
            babysit(a_board_watch(copy, host, classifier, sink))
            results.append((host.calls, capsys.readouterr().out))

        assert results[0] == results[1]
        output = results[0][1]
        assert "#1" in output
        assert "\\" not in output
        assert "\r" not in output
        assert str(tmp_path) not in output

    def test_no_watch_file_log_or_notification_holds_a_comment_text_or_a_token(
        self,
        root: Path,
        heads: Dict[str, str],
        host: WatchHost,
        classifier: ScriptedClassifier,
        sink: RecordingSink,
        caplog: pytest.LogCaptureFixture,
        monkeypatch: pytest.MonkeyPatch,
        token: str,
    ) -> None:
        monkeypatch.setenv("GITHUB_TOKEN", token)
        caplog.set_level(logging.DEBUG)
        self._serve_every_kind(host, heads)
        serve(host, a_pull(4, heads), a_comment("c5", f"MARK-FOUR use {token}"))

        babysit(a_board_watch(root, host, classifier, sink))

        written = b"".join(watch_files(root).values()).decode("utf-8")
        told = "".join(notification.to_json() for notification in sink.delivered)
        assert written
        assert told
        for text in (written, caplog.text, told):
            assert "MARK-" not in text
            assert "Rename the variable" not in text
            assert token not in text
