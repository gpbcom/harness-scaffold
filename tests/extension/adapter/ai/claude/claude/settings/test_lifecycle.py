from __future__ import annotations

import json
from pathlib import Path
from typing import Callable, Dict

from pydantic import JsonValue

from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.drift.folder.folder import ToolFolder
from hscaffold.engine.managed.file.ignore.ignore import GitIgnoreFile
from hscaffold.engine.managed.file.settings.settings import SettingsFile
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.engine.managed.manifest.manifest import Manifest


class TestClaudeCodeAdapterLifecycle:
    SETTINGS = ".claude/settings.json"
    LOCAL = ".claude/settings.local.json"

    def _write_team_settings(self, project: Path, team: Dict[str, JsonValue]) -> Path:
        path = project / self.SETTINGS
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(SettingsFile().to_text(team), encoding="utf-8")
        return path

    def test_an_upgrade_keeps_the_teams_keys_and_adds_the_harness_keys_once(
        self, project_root: Path, harness_settings: Dict[str, JsonValue], team_settings: Dict[str, JsonValue]
    ) -> None:
        path = self._write_team_settings(project_root, team_settings)
        settings = SettingsFile()

        assert settings.upgrade(path, harness_settings) is True
        first = path.read_bytes()
        assert settings.upgrade(path, harness_settings) is False

        assert path.read_bytes() == first
        data = json.loads(first)
        allow = data["permissions"]["allow"]
        assert sorted(allow) == sorted(["Bash(npm test)", "Bash(hscaffold doctor)"])
        assert data["permissions"]["deny"] == harness_settings["permissions"]["deny"]  # type: ignore[index,call-overload]
        commands = [hook["command"] for entry in data["hooks"]["PreToolUse"] for hook in entry["hooks"]]
        assert commands.count("./scripts/lint.sh") == 1
        assert commands.count("hscaffold hook guard-git") == 1
        assert commands.count("hscaffold hook guard-confirm") == 1

    def test_a_removed_deny_entry_fails_the_key_check_and_names_the_key(
        self, project_root: Path, harness_settings: Dict[str, JsonValue]
    ) -> None:
        path = project_root / self.SETTINGS
        settings = SettingsFile()
        settings.upgrade(path, harness_settings)
        assert settings.key_report(project_root, self.SETTINGS, harness_settings).is_clean

        data = json.loads(path.read_text(encoding="utf-8"))
        data["permissions"]["deny"].remove("Bash(git push:*)")
        path.write_text(json.dumps(data), encoding="utf-8")
        report = settings.key_report(project_root, self.SETTINGS, harness_settings)

        assert not report.is_clean
        assert any('permissions.deny["Bash(git push:*)"]' in str(finding.detail) for finding in report.findings)

    def test_the_personal_settings_are_never_touched_and_are_git_ignored(
        self, project_root: Path, adapter: ClaudeCodeAdapter, harness_settings: Dict[str, JsonValue]
    ) -> None:
        local = project_root / self.LOCAL
        local.parent.mkdir(parents=True)
        local.write_text('{"personal": true}\n', encoding="utf-8")
        before = TextFile().digest_of(local)

        SettingsFile().upgrade(project_root / self.SETTINGS, harness_settings)
        GitIgnoreFile().ensure(project_root, adapter.folder_exceptions(AiToolScope.PROJECT))

        assert TextFile().digest_of(local) == before
        assert GitIgnoreFile().lists(project_root, self.LOCAL)
        assert GitIgnoreFile().lists(project_root, ".claude/worktrees/")

    def test_a_file_planted_in_the_tool_folder_is_reported_and_the_generated_ones_are_clean(
        self, project_root: Path, adapter: ClaudeCodeAdapter, generate_project: Callable[[bool], Manifest]
    ) -> None:
        manifest = generate_project(False)
        scope = AiToolScope.PROJECT
        managed = [entry.path for entry in manifest.files]

        def folder() -> ToolFolder:
            return ToolFolder(project_root, adapter.tool_folders(scope), managed, adapter.folder_exceptions(scope))

        assert folder().report().is_clean
        (project_root / ".claude" / "notes.md").write_text("notes\n", encoding="utf-8")
        report = folder().report()

        assert not report.is_clean
        assert [finding.path for finding in report.findings] == [".claude/notes.md"]
        assert all(finding.detail == ToolFolder.UNMANAGED_DETAIL for finding in report.findings)

    def test_an_uninstall_leaves_only_the_personal_settings_and_the_teams_keys(
        self,
        project_root: Path,
        harness_settings: Dict[str, JsonValue],
        team_settings: Dict[str, JsonValue],
        generate_project: Callable[[bool], Manifest],
    ) -> None:
        settings_path = self._write_team_settings(project_root, team_settings)
        local = project_root / self.LOCAL
        local.write_text("{}\n", encoding="utf-8")
        SettingsFile().upgrade(settings_path, harness_settings)
        manifest = generate_project(True)

        for entry in manifest.files:
            (project_root / entry.path).unlink()
        for folder in sorted((project_root / ".claude").rglob("*"), key=lambda item: len(item.parts), reverse=True):
            if folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
        SettingsFile().uninstall(settings_path, harness_settings)

        remaining = sorted(path.name for path in (project_root / ".claude").rglob("*") if path.is_file())
        assert remaining == ["settings.json", "settings.local.json"]
        assert json.loads(settings_path.read_text(encoding="utf-8")) == team_settings
