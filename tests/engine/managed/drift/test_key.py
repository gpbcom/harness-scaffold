from __future__ import annotations

import hashlib
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

import pytest

from hscaffold.engine.managed.drift.drift import DriftCheck
from hscaffold.engine.managed.file.key.key import KeyManagedFile
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.model.engine.managed.drift.report.report import DriftReport
from hscaffold.model.engine.managed.manifest.key.key import ManagedKey


class TestDriftCheckKeys:
    CODEX: ClassVar[str] = ".codex/config.toml"
    MCP: ClassVar[str] = ".mcp.json"
    SETTINGS: ClassVar[str] = ".claude/settings.json"
    RENDERS: ClassVar[Dict[str, str]] = {
        ".codex/config.toml": (
            'sandbox_mode = "workspace-write"\n\n'
            "[mcp_servers.harness]\n"
            'command = "uvx"\n'
            'args = ["harness-server@1.2.3"]\n'
        ),
        ".mcp.json": '{"mcpServers": {"harness": {"command": "uvx", "args": ["harness-server@1.2.3"]}}}\n',
        ".claude/settings.json": '{"permissions": {"deny": ["Read(.env)", "Read(secrets/**)"]}}\n',
    }
    TEAM: ClassVar[Dict[str, str]] = {
        ".codex/config.toml": (
            "# The team's own settings.\n"
            'model = "team-model"\n'
            'sandbox_mode = "workspace-write"\n\n'
            "[mcp_servers.harness]\n"
            'command = "uvx"\n'
            'args = ["harness-server@1.2.3"]\n\n'
            "[mcp_servers.team]\n"
            'command = "team-server"\n'
        ),
        ".mcp.json": (
            '{"team": true, "mcpServers": {"team": {"command": "team-server"}, '
            '"harness": {"command": "uvx", "args": ["harness-server@1.2.3"]}}}\n'
        ),
        ".claude/settings.json": (
            '{"model": "team-model", "permissions": {"deny": ["Read(team)", "Read(.env)", "Read(secrets/**)"]}}\n'
        ),
    }

    def _put(self, root: Path, path: str, text: str) -> None:
        target = root.joinpath(*path.split("/"))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")

    def _installed(self, root: Path, *paths: str) -> Tuple[Dict[str, str], Dict[str, List[ManagedKey]]]:
        key_files = KeyManagedFile()
        expected: Dict[str, str] = {}
        keys: Dict[str, List[ManagedKey]] = {}
        for path in paths:
            part = key_files.part(path, self.RENDERS[path].encode("utf-8"))
            expected[path] = key_files.digest(part)
            keys[path] = key_files.keys(part)
            self._put(root, path, self.TEAM[path])
        return expected, keys

    def _found(self, report: DriftReport) -> List[Tuple[str, DriftState, Optional[str]]]:
        return [(finding.path, finding.state, finding.detail) for finding in report.findings]

    def test_team_keys_added_to_key_managed_files_report_no_finding(self, tmp_path: Path) -> None:
        expected, keys = self._installed(tmp_path, self.CODEX, self.MCP, self.SETTINGS)
        report = DriftCheck(tmp_path, expected, keys=keys, key_files=KeyManagedFile()).check()
        assert report.findings == []

    @pytest.mark.parametrize(
        ("path", "old", "new", "key"),
        [
            (".codex/config.toml", '"workspace-write"', '"danger-full-access"', "sandbox_mode"),
            (".claude/settings.json", ', "Read(.env)"', "", 'permissions.deny["Read(.env)"]'),
        ],
        ids=["sandbox-mode", "deny-entry"],
    )
    def test_a_team_value_on_a_harness_key_is_one_drifted_finding_naming_the_key(
        self, tmp_path: Path, path: str, old: str, new: str, key: str
    ) -> None:
        expected, keys = self._installed(tmp_path, path)
        self._put(tmp_path, path, self.TEAM[path].replace(old, new))
        report = DriftCheck(tmp_path, expected, keys=keys).check()
        assert self._found(report) == [(path, DriftState.DRIFTED, key)]

    @pytest.mark.parametrize("path", [".codex/config.toml", ".mcp.json"])
    def test_a_removed_key_managed_file_is_missing(self, tmp_path: Path, path: str) -> None:
        expected, keys = self._installed(tmp_path, path)
        tmp_path.joinpath(*path.split("/")).unlink()
        report = DriftCheck(tmp_path, expected, keys=keys).check()
        assert [(finding.path, finding.state) for finding in report.findings] == [(path, DriftState.MISSING)]

    @pytest.mark.parametrize("path", [".codex/config.toml", ".mcp.json"])
    def test_an_unparsable_key_managed_file_is_unreadable(self, tmp_path: Path, path: str) -> None:
        expected, keys = self._installed(tmp_path, path)
        self._put(tmp_path, path, "{ not = [valid\n")
        report = DriftCheck(tmp_path, expected, keys=keys).check()
        assert [(finding.path, finding.state) for finding in report.findings] == [(path, DriftState.UNREADABLE)]

    def test_a_file_without_keys_is_checked_by_its_whole_hash(self, tmp_path: Path) -> None:
        expected, keys = self._installed(tmp_path, self.MCP)
        rules = b"# Project\nRules.\n"
        expected["CLAUDE.md"] = "sha256:" + hashlib.sha256(rules).hexdigest()
        self._put(tmp_path, "CLAUDE.md", "# Project\nRules.\n")
        check = DriftCheck(tmp_path, expected, keys=keys)
        assert check.check().findings == []
        self._put(tmp_path, "CLAUDE.md", "# Project\nEdited.\n")
        assert self._found(check.check()) == [("CLAUDE.md", DriftState.DRIFTED, None)]

    def test_an_empty_list_of_keys_accepts_team_servers_and_reports_a_removed_file(self, tmp_path: Path) -> None:
        key_files = KeyManagedFile()
        part = key_files.part(self.MCP, b'{"mcpServers": {}}\n')
        self._put(tmp_path, self.MCP, '{"mcpServers": {"team": {"command": "team-server"}}}\n')
        check = DriftCheck(tmp_path, {self.MCP: key_files.digest(part)}, keys={self.MCP: []})
        assert check.check().findings == []
        tmp_path.joinpath(self.MCP).unlink()
        assert self._found(check.check()) == [(self.MCP, DriftState.MISSING, None)]

    def test_a_key_managed_path_with_no_manifest_keys_is_checked_by_its_whole_hash(self, tmp_path: Path) -> None:
        expected, _ = self._installed(tmp_path, self.MCP)
        report = DriftCheck(tmp_path, expected, keys={}).check()
        assert self._found(report) == [(self.MCP, DriftState.DRIFTED, None)]
