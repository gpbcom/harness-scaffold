from __future__ import annotations

# Standard library imports
import hashlib
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.manifest.entry.enums import ManifestOwner
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.module.lifecycle.own.entry.entry import OwnedEntry
from hscaffold.module.lifecycle.own.exception import (
    SEOwnPathGenerated,
    SEOwnPathInvalid,
    SEOwnPathNotInToolFolder,
)


class TestOwnedEntry:
    FOLDERS: ClassVar[List[str]] = [".claude", ".codex"]
    EXCEPTIONS: ClassVar[List[str]] = [".claude/settings.local.json", ".claude/worktrees/"]
    CONTENT: ClassVar[bytes] = b"# Deploy\n\nShip it.\n"

    def _manifest(self, path: str, owner: Optional[str] = None) -> Manifest:
        entry: Dict[str, JsonValue] = {
            "path": path,
            "tool": "team" if owner == "team" else "claude-code",
            "kind": "skill",
            "template": "none" if owner == "team" else "skills/board",
            "hash": "sha256:" + "0" * 64,
        }
        if owner is not None:
            entry["owner"] = owner
        return Manifest.model_validate(
            {"manifest-version": 1, "engine-version": "1.0.0", "scope": "project", "root": ".", "files": [entry]}
        )

    @pytest.mark.parametrize(
        ("path", "expected"),
        [
            (".claude/skills/deploy/SKILL.md", ".claude/skills/deploy/SKILL.md"),
            (".claude\\skills\\deploy\\SKILL.md", ".claude/skills/deploy/SKILL.md"),
            ("./.claude/agents/dba.md", ".claude/agents/dba.md"),
            (".\\.claude\\agents\\dba.md", ".claude/agents/dba.md"),
        ],
    )
    def test_a_path_is_normalised_to_forward_slashes(self, path: str, expected: str) -> None:
        assert OwnedEntry().normalise(path) == expected

    @pytest.mark.parametrize(
        "path",
        [
            "",
            "./",
            "/etc/passwd",
            "\\server\\share",
            "C:/work/a.md",
            "c:\\work\\a.md",
            "../a.md",
            ".claude/../a.md",
            ".claude\\..\\a.md",
            ".claude//a.md",
            ".claude/./a.md",
            ".claude/skills/",
        ],
    )
    def test_a_path_that_is_not_a_plain_relative_one_is_refused(self, path: str) -> None:
        with pytest.raises(SEOwnPathInvalid):
            OwnedEntry().normalise(path)

    @pytest.mark.parametrize(
        "path", [".claude/skills/deploy/SKILL.md", ".codex/agents/dba.toml", ".claude/settings.local.json.bak"]
    )
    def test_a_file_of_a_tool_folder_that_nothing_generates_may_be_marked(self, path: str) -> None:
        OwnedEntry().check(path, None, self.FOLDERS, self.EXCEPTIONS)

    def test_a_team_owned_entry_may_be_marked_again(self) -> None:
        path = ".claude/skills/deploy/SKILL.md"

        OwnedEntry().check(path, self._manifest(path, "team"), self.FOLDERS, self.EXCEPTIONS)

    def test_a_managed_file_is_refused_and_the_override_folder_is_named(self) -> None:
        path = ".claude/skills/board/SKILL.md"

        with pytest.raises(SEOwnPathGenerated) as raised:
            OwnedEntry().check(path, self._manifest(path), self.FOLDERS, self.EXCEPTIONS)

        assert ".hscaffold/overrides/" in raised.value.action

    @pytest.mark.parametrize(
        "path",
        [".claude/settings.local.json", ".claude/worktrees/one/file.md", ".claude/worktrees/notes.md"],
    )
    def test_an_exception_of_the_folder_is_refused_and_the_override_folder_is_named(self, path: str) -> None:
        with pytest.raises(SEOwnPathGenerated) as raised:
            OwnedEntry().check(path, None, self.FOLDERS, self.EXCEPTIONS)

        assert ".hscaffold/overrides/" in raised.value.action

    @pytest.mark.parametrize("path", ["src/app.py", "AGENTS.md", ".claudex/skills/a.md"])
    def test_a_path_outside_every_tool_folder_is_refused(self, path: str) -> None:
        with pytest.raises(SEOwnPathNotInToolFolder):
            OwnedEntry().check(path, None, self.FOLDERS, self.EXCEPTIONS)

    @pytest.mark.parametrize(
        ("path", "kind"),
        [
            (".claude/skills/deploy/SKILL.md", ManagedFileKind.SKILL),
            (".claude/agents/dba.md", ManagedFileKind.AGENT),
            (".claude/commands/ship.md", ManagedFileKind.COMMAND),
            (".claude/hooks/lint.py", ManagedFileKind.HOOK),
            (".claude/rules/style.md", ManagedFileKind.RULE),
            (".codex/agents/dba.toml", ManagedFileKind.AGENT),
            (".claude/notes.md", ManagedFileKind.SKELETON),
            (".claude/templates/a.md", ManagedFileKind.SKELETON),
        ],
    )
    def test_the_kind_is_read_from_the_first_folder_below_the_tool_folder(
        self, path: str, kind: ManagedFileKind
    ) -> None:
        assert OwnedEntry().kind_of(path, self.FOLDERS) is kind

    @pytest.mark.parametrize(
        ("path", "kind"),
        [(".claude/agents/dba.md", ManagedFileKind.RULE), (".claude/skills/a/SKILL.md", ManagedFileKind.CI)],
    )
    def test_the_kinds_and_their_default_come_from_app_yaml(
        self, tmp_path: Path, path: str, kind: ManagedFileKind
    ) -> None:
        config = tmp_path / "app.yaml"
        config.write_text("team-file-kinds:\n  folders:\n    agents: rule\n  default: ci\n", encoding="utf-8")

        assert OwnedEntry(app_config=AppConfigFile(config)).kind_of(path, self.FOLDERS) is kind

    def test_a_built_entry_is_team_owned_and_holds_the_hash_of_the_bytes(self) -> None:
        path = ".claude/skills/deploy/SKILL.md"

        entry = OwnedEntry().build(path, self.CONTENT, self.FOLDERS)

        assert entry.path == path
        assert entry.tool == "team"
        assert entry.template == "none"
        assert entry.kind is ManagedFileKind.SKILL
        assert entry.owner is ManifestOwner.TEAM
        assert entry.override is None
        assert entry.hash == "sha256:" + hashlib.sha256(self.CONTENT).hexdigest()
