from __future__ import annotations

import socket
from pathlib import Path
from typing import Callable, Dict, List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed.drift.drift import DriftCheck
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from tests.engine.managed.drift.conftest import DriftScope


class TestDriftCheck:
    def test_nothing_changed_gives_a_clean_report(self, scope: DriftScope) -> None:
        report = DriftCheck(scope.root, scope.expected).check()
        assert report.findings == []
        assert report.exit_code == ExitCode.SUCCESS

    def test_a_file_edited_by_hand_is_drifted(self, scope: DriftScope) -> None:
        (scope.root / "CLAUDE.md").write_bytes(b"# Project\nEdited.\n")
        report = DriftCheck(scope.root, scope.expected).check()
        assert [(f.path, f.state) for f in report.findings] == [("CLAUDE.md", DriftState.DRIFTED)]
        assert report.exit_code == ExitCode.FAILURE

    def test_a_deleted_file_is_missing(self, scope: DriftScope) -> None:
        (scope.root / ".claude" / "agents" / "planner.md").unlink()
        report = DriftCheck(scope.root, scope.expected).check()
        assert [(f.path, f.state) for f in report.findings] == [(".claude/agents/planner.md", DriftState.MISSING)]
        assert report.exit_code == ExitCode.FAILURE

    def test_a_changed_override_is_no_drift(self, scope: DriftScope) -> None:
        folder = scope.root / ".hscaffold" / "overrides"
        (folder / "CLAUDE.md").write_bytes(b"# Changed\n")
        (folder / "extra.md").write_bytes(b"new\n")
        report = DriftCheck(scope.root, scope.expected).check()
        assert report.findings == []
        assert report.exit_code == ExitCode.SUCCESS

    @pytest.mark.parametrize(
        "transform",
        [
            lambda data: data.replace(b"\n", b"\r\n"),
            lambda data: b"\xef\xbb\xbf" + data,
            lambda data: b"\xef\xbb\xbf" + data.replace(b"\n", b"\r\n"),
        ],
        ids=["crlf", "bom", "bom-and-crlf"],
    )
    def test_line_endings_and_a_byte_order_mark_are_no_drift(
        self, scope: DriftScope, transform: Callable[[bytes], bytes]
    ) -> None:
        target = scope.root / "CLAUDE.md"
        target.write_bytes(transform(target.read_bytes()))
        report = DriftCheck(scope.root, scope.expected).check()
        assert report.findings == []
        assert report.exit_code == ExitCode.SUCCESS

    def test_a_folder_in_place_of_a_file_is_unreadable(self, scope: DriftScope) -> None:
        target = scope.root / "CLAUDE.md"
        target.unlink()
        target.mkdir()
        report = DriftCheck(scope.root, scope.expected).check()
        assert len(report.findings) == 1
        assert report.findings[0].path == "CLAUDE.md"
        assert report.findings[0].state == DriftState.UNREADABLE
        assert report.findings[0].detail
        assert report.exit_code == ExitCode.FAILURE

    def test_several_problems_are_listed_sorted_by_path(self, scope: DriftScope) -> None:
        (scope.root / "CLAUDE.md").write_bytes(b"edited\n")
        (scope.root / ".claude" / "agents" / "worker.md").unlink()
        planner = scope.root / ".claude" / "agents" / "planner.md"
        planner.unlink()
        planner.mkdir()
        report = DriftCheck(scope.root, scope.expected).check()
        found: List[Tuple[str, DriftState]] = [(f.path, f.state) for f in report.findings]
        assert found == [
            (".claude/agents/planner.md", DriftState.UNREADABLE),
            (".claude/agents/worker.md", DriftState.MISSING),
            ("CLAUDE.md", DriftState.DRIFTED),
        ]

    def test_check_writes_nothing(
        self, scope: DriftScope, snapshot: Callable[[Path], Dict[str, Tuple[bytes, int]]]
    ) -> None:
        (scope.root / "CLAUDE.md").write_bytes(b"edited\n")
        (scope.root / ".claude" / "agents" / "worker.md").unlink()
        before = snapshot(scope.root)
        DriftCheck(scope.root, scope.expected).check()
        assert snapshot(scope.root) == before

    def test_check_needs_no_network_and_no_credential(self, scope: DriftScope, monkeypatch: pytest.MonkeyPatch) -> None:
        def refuse(*args: str, **kwargs: str) -> None:
            raise AssertionError("network used")

        monkeypatch.setattr(socket.socket, "connect", refuse)
        monkeypatch.setattr(socket, "create_connection", refuse)
        for name in ("GITHUB_TOKEN", "GH_TOKEN", "ANTHROPIC_API_KEY", "OPENAI_API_KEY"):
            monkeypatch.delenv(name, raising=False)
        (scope.root / "CLAUDE.md").write_bytes(b"edited\n")
        report = DriftCheck(scope.root, scope.expected).check()
        assert [(f.path, f.state) for f in report.findings] == [("CLAUDE.md", DriftState.DRIFTED)]

    def test_an_empty_expected_mapping_gives_a_clean_report(self, scope: DriftScope) -> None:
        report = DriftCheck(scope.root, {}).check()
        assert report.findings == []
        assert report.exit_code == ExitCode.SUCCESS
