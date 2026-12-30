from __future__ import annotations

# Standard library imports
import json
import tomllib
from pathlib import Path
from typing import Callable, Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.file.key.key import KeyManagedFile
from hscaffold.model.engine.managed.drift.finding.enums import DriftState


@pytest.mark.parametrize(
    ("path", "render", "team", "servers", "load"),
    [
        (
            ".mcp.json",
            '{"mcpServers": {"hscaffold": {"command": "harness-server"}}}\n',
            '{"mcpServers": {"team": {"command": "team-server"}}, "teamKey": "team-value"}\n',
            "mcpServers",
            json.loads,
        ),
        (
            ".codex/config.toml",
            '[mcp_servers.hscaffold]\ncommand = "harness-server"\n',
            'teamKey = "team-value"\n\n[mcp_servers.team]\ncommand = "team-server"\n',
            "mcp_servers",
            tomllib.loads,
        ),
    ],
    ids=["json", "toml"],
)
class TestKeyManagedLifecycle:
    def _team_file(self, root: Path, path: str, team: str) -> Path:
        file = root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(team, encoding="utf-8")
        return file

    def test_writing_twice_writes_once_and_keeps_the_team_server_and_key(
        self,
        tmp_path: Path,
        path: str,
        render: str,
        team: str,
        servers: str,
        load: Callable[[str], Dict[str, JsonValue]],
    ) -> None:
        file = self._team_file(tmp_path, path, team)
        managed = KeyManagedFile()
        part = managed.part(path, render.encode("utf-8"))

        first = managed.write(tmp_path, part)
        written = file.read_bytes()
        second = managed.write(tmp_path, part)

        assert (first, second) == (True, False)
        assert file.read_bytes() == written
        assert load(written.decode("utf-8")) == {
            servers: {"team": {"command": "team-server"}, "hscaffold": {"command": "harness-server"}},
            "teamKey": "team-value",
        }

    def test_drift_names_a_changed_harness_key_only(
        self,
        tmp_path: Path,
        path: str,
        render: str,
        team: str,
        servers: str,
        load: Callable[[str], Dict[str, JsonValue]],
    ) -> None:
        file = self._team_file(tmp_path, path, team)
        managed = KeyManagedFile()
        part = managed.part(path, render.encode("utf-8"))
        keys = managed.keys(part)
        managed.write(tmp_path, part)
        clean = managed.drift(tmp_path, path, keys)

        text = file.read_text(encoding="utf-8")
        for old, new in [("harness-server", "changed"), ("team-server", "moved"), ("team-value", "edited")]:
            text = text.replace(old, new)
        file.write_text(text, encoding="utf-8")
        report = managed.drift(tmp_path, path, keys)

        assert clean.findings == []
        assert [(finding.path, finding.state, finding.detail) for finding in report.findings] == [
            (path, DriftState.DRIFTED, f"{servers}.hscaffold.command")
        ]

    def test_uninstall_keeps_the_file_while_team_keys_remain(
        self,
        tmp_path: Path,
        path: str,
        render: str,
        team: str,
        servers: str,
        load: Callable[[str], Dict[str, JsonValue]],
    ) -> None:
        file = self._team_file(tmp_path, path, team)
        managed = KeyManagedFile()
        part = managed.part(path, render.encode("utf-8"))
        managed.write(tmp_path, part)

        changed = managed.uninstall(tmp_path, path, managed.keys(part))

        assert changed is True
        assert load(file.read_text(encoding="utf-8")) == load(team)

    def test_uninstall_deletes_the_file_when_only_harness_keys_were_there(
        self,
        tmp_path: Path,
        path: str,
        render: str,
        team: str,
        servers: str,
        load: Callable[[str], Dict[str, JsonValue]],
    ) -> None:
        file = self._team_file(tmp_path, path, team)
        file.unlink()
        managed = KeyManagedFile()
        part = managed.part(path, render.encode("utf-8"))
        managed.write(tmp_path, part)

        changed = managed.uninstall(tmp_path, path, managed.keys(part))

        assert changed is True
        assert not file.exists()
