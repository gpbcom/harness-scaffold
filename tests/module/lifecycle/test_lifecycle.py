from __future__ import annotations

import re
from pathlib import Path

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.exception import SELifecycleConfigRefused, SELifecycleManifestUnreadable
from hscaffold.module.lifecycle.flow import LifecycleFlow


def a_flow(tmp_path: Path) -> LifecycleFlow:
    return LifecycleFlow(ScopeRoots(project=tmp_path / "project", home=tmp_path / "home"), AiToolScope.PROJECT)


class TestLifecycleFlow:
    def test_the_shared_constants(self) -> None:
        assert LifecycleFlow.CONFIG_FILE == "harness.yaml"
        assert LifecycleFlow.YES_OPTION == "--yes"
        assert LifecycleFlow.SCOPES == (AiToolScope.PROJECT, AiToolScope.GLOBAL)

    def test_the_constructor_keeps_the_roots_and_the_scope_and_builds_a_console(self, tmp_path: Path) -> None:
        flow = a_flow(tmp_path)
        assert flow.roots.project == tmp_path / "project"
        assert flow.scope == AiToolScope.PROJECT
        assert isinstance(flow.console, TerminalConsole)

    def test_the_manifest_location_is_below_the_scope_root(self, tmp_path: Path) -> None:
        assert a_flow(tmp_path)._manifest_location() == ".hscaffold/manifest.json"

    def test_the_backup_stamp_is_a_utc_time(self, tmp_path: Path) -> None:
        assert re.fullmatch(r"\d{8}T\d{6}Z", a_flow(tmp_path)._backup_stamp())

    def test_a_missing_configuration_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SELifecycleConfigRefused):
            a_flow(tmp_path)._load_config()

    def test_no_manifest_reads_as_none(self, tmp_path: Path) -> None:
        assert a_flow(tmp_path)._read_manifest(tmp_path) is None

    def test_an_unreadable_manifest_is_refused(self, tmp_path: Path) -> None:
        folder = tmp_path / ".hscaffold"
        folder.mkdir()
        (folder / "manifest.json").write_text("not json", encoding="utf-8")
        with pytest.raises(SELifecycleManifestUnreadable):
            a_flow(tmp_path)._read_manifest(tmp_path)
