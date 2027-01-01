from __future__ import annotations

# Standard library imports
import copy
import tomllib
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.file.toml.toml import TomlSettingsFile


class TestTomlMerge:
    def merged(self, path: Path, current: str, harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(current.encode("utf-8"))
        TomlSettingsFile().upgrade(path, harness)
        return tomllib.loads(path.read_text(encoding="utf-8"))

    def test_the_merged_file_reads_back_as_the_team_data_and_the_harness_part(
        self, team_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        TomlSettingsFile().upgrade(team_path, harness)
        assert tomllib.loads(team_path.read_text(encoding="utf-8")) == {
            "model": "team-model",
            "file_opener": "vscode",
            "hide_agent_reasoning": True,
            "sandbox_mode": "workspace-write",
            "approval_policy": "on-request",
            "mcp_servers": {
                "team": {"command": "team-server", "args": ["--port", "8080"]},
                "hscaffold": {"command": "hscaffold", "args": ["mcp", "serve"]},
            },
        }

    def test_every_line_of_the_team_is_kept_in_its_order_with_its_comments(
        self, team_path: Path, team_lines: List[str], harness: Dict[str, JsonValue]
    ) -> None:
        TomlSettingsFile().upgrade(team_path, harness)
        remaining = iter(team_path.read_text(encoding="utf-8").splitlines())
        assert all(line in remaining for line in team_lines)

    def test_a_missing_harness_key_comes_after_the_keys_of_the_team_in_its_table(
        self, team_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        TomlSettingsFile().upgrade(team_path, harness)
        data = tomllib.loads(team_path.read_text(encoding="utf-8"))
        assert list(data) == [
            "model",
            "file_opener",
            "hide_agent_reasoning",
            "sandbox_mode",
            "approval_policy",
            "mcp_servers",
        ]
        assert list(data["mcp_servers"]) == ["team", "hscaffold"]

    @pytest.mark.parametrize(
        ("key", "value"),
        [("sandbox_mode", "danger-full-access"), ("approval_policy", "never")],
    )
    def test_a_team_value_on_a_harness_key_gets_the_value_of_the_harness(
        self, config_path: Path, team_text: str, harness: Dict[str, JsonValue], key: str, value: str
    ) -> None:
        data = self.merged(config_path, f'{key} = "{value}"\n{team_text}', harness)
        assert data[key] == harness[key]
        assert data["model"] == "team-model"
        assert next(iter(data)) == key

    def test_a_harness_table_is_merged_key_by_key_into_the_table_of_the_team(
        self, config_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        current = '[mcp_servers.hscaffold]\ncommand = "other"\nstartup_timeout_sec = 30  # slow laptop\n'
        data = self.merged(config_path, current, harness)
        assert data["mcp_servers"] == {
            "hscaffold": {"command": "hscaffold", "startup_timeout_sec": 30, "args": ["mcp", "serve"]}
        }
        assert "# slow laptop" in config_path.read_text(encoding="utf-8")

    def test_an_array_gets_only_its_missing_items_appended(self, config_path: Path) -> None:
        data = self.merged(config_path, 'notify = ["team", "shared"]\n', {"notify": ["shared", "harness"]})
        assert data == {"notify": ["team", "shared", "harness"]}

    def test_the_harness_part_is_not_mutated(self, team_path: Path, harness: Dict[str, JsonValue]) -> None:
        before = copy.deepcopy(harness)
        TomlSettingsFile().upgrade(team_path, harness)
        assert harness == before

    def test_a_merged_file_has_no_differences(self, team_path: Path, harness: Dict[str, JsonValue]) -> None:
        settings = TomlSettingsFile()
        settings.upgrade(team_path, harness)
        data = settings.parse(".codex/config.toml", team_path.read_text(encoding="utf-8")).model_dump()["data"]
        assert settings.differences(data, harness) == []

    def test_a_file_with_crlf_line_ends_gives_the_same_bytes_as_one_with_lf(
        self, tmp_path: Path, team_text: str, harness: Dict[str, JsonValue]
    ) -> None:
        unix = tmp_path / "unix.toml"
        windows = tmp_path / "windows.toml"
        unix.write_bytes(team_text.encode("utf-8"))
        windows.write_bytes(team_text.replace("\n", "\r\n").encode("utf-8"))
        settings = TomlSettingsFile()
        settings.upgrade(unix, harness)
        settings.upgrade(windows, harness)
        assert windows.read_bytes() == unix.read_bytes()
        assert b"\r" not in windows.read_bytes()
        assert windows.read_bytes().endswith(b"\n")

    @pytest.mark.parametrize(
        "data",
        [
            {"a": 1},
            {"b": "é", "a": [1, 2], "table": {"nested": {"flag": False}}},
            {"servers": [{"name": "one"}, {"name": "two"}]},
        ],
    )
    def test_to_text_renders_toml_ending_with_one_line_feed(self, data: Dict[str, JsonValue]) -> None:
        text = TomlSettingsFile().to_text(data)
        assert tomllib.loads(text) == data
        assert text.endswith("\n")
        assert not text.endswith("\n\n")
        assert "\r" not in text
