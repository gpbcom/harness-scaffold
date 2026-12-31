from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.upgrade.upgrade import Upgrade
from tests.module.lifecycle.fixed_lookup import FixedLookup
from tests.module.lifecycle.tty import TtyProbe
from tests.module.lifecycle.upgrade.upgrade.clash.folder_echo import FolderEchoAdapter
from tests.module.lifecycle.upgrade.upgrade.helpers import (
    AGENT_PATH,
    AGENT_TEXT,
    ENGINE_VERSION,
    NEWER_AGENT_TEMPLATE,
    agent_spec,
    backup_files,
    install,
    instructions_spec,
    snapshot,
    write_templates,
)

TEAM_BYTES = b"Our own planner.\n"
RENAMED_PATH = ".claude/agents/planner-team.md"
OVERRIDE_PATH = f".hscaffold/overrides/{AGENT_PATH}"


class TestUpgradeClash:
    @pytest.fixture(autouse=True)
    def team_file(self, roots: ScopeRoots, project: Path, templates: Path) -> None:
        install(roots, templates, [instructions_spec()])
        target = project / AGENT_PATH
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(TEAM_BYTES)
        manifest = ManifestFile().read(project)
        assert manifest is not None
        entry = ManifestEntry.model_validate(
            {
                "path": AGENT_PATH,
                "tool": "team",
                "kind": ManagedFileKind.AGENT,
                "template": "none",
                "hash": TextFile().digest(TEAM_BYTES),
                "owner": "team",
            }
        )
        updated = manifest.model_copy(update={"files": [*manifest.files, entry]})
        ManifestFile().save(updated, ManifestFile().location(project))

    def upgraded(
        self,
        roots: ScopeRoots,
        templates: Path,
        answers: str = "",
        interactive: bool = True,
        assume_yes: bool = False,
        dry_run: bool = False,
    ) -> Tuple[ExitCode, str]:
        probe = TtyProbe(answers=answers, interactive=interactive)
        adapter = FolderEchoAdapter([instructions_spec(), agent_spec()])
        upgrade = Upgrade(
            roots,
            ENGINE_VERSION,
            dry_run=dry_run,
            assume_yes=assume_yes,
            lookup=FixedLookup({"claude-code": adapter}, templates),
            console=TerminalConsole(probe=probe),
        )
        code = asyncio.run(upgrade.upgrade())
        return code, " ".join(probe.output.getvalue().split())

    def team_paths(self, project: Path) -> List[str]:
        manifest = ManifestFile().read(project)
        assert manifest is not None
        return [entry.path for entry in manifest.files if manifest.is_team_owned(entry.path)]

    def test_without_a_terminal_and_without_yes_nothing_is_written_for_the_clashing_path(
        self, roots: ScopeRoots, project: Path, templates: Path
    ) -> None:
        before = snapshot(project)

        _, output = self.upgraded(roots, templates, interactive=False)

        assert f"kept {AGENT_PATH} team-owned, the harness now writes this path" in output
        assert snapshot(project) == before
        assert self.team_paths(project) == [AGENT_PATH]

    def test_a_dry_run_shows_the_clash_and_writes_nothing(
        self, roots: ScopeRoots, project: Path, templates: Path
    ) -> None:
        before = snapshot(project)

        _, output = self.upgraded(roots, templates, dry_run=True)

        assert f"kept {AGENT_PATH}" in output
        assert snapshot(project) == before

    def test_a_declined_write_renames_and_writes_nothing(
        self, roots: ScopeRoots, project: Path, templates: Path
    ) -> None:
        write_templates(templates, agent=NEWER_AGENT_TEMPLATE, instructions="# Newer rules of {{project.name}}\n")
        before = snapshot(project)

        self.upgraded(roots, templates, answers="rename\nn\n")

        assert snapshot(project) == before

    def test_yes_renames_the_team_file_and_writes_the_harness_file(
        self, roots: ScopeRoots, project: Path, templates: Path
    ) -> None:
        _, output = self.upgraded(roots, templates, assume_yes=True)

        manifest = ManifestFile().read(project)
        assert manifest is not None
        assert f"Renamed {AGENT_PATH} to {RENAMED_PATH}." in output
        assert (project / RENAMED_PATH).read_bytes() == TEAM_BYTES
        assert (project / AGENT_PATH).read_bytes() == AGENT_TEXT
        assert self.team_paths(project) == [RENAMED_PATH]
        assert manifest.is_managed(AGENT_PATH)
        assert not manifest.is_team_owned(AGENT_PATH)

    def test_a_second_run_after_a_rename_changes_nothing(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path
    ) -> None:
        self.upgraded(roots, templates, assume_yes=True)
        before = (snapshot(project), snapshot(home))

        code, _ = self.upgraded(roots, templates, assume_yes=True)

        assert code == ExitCode.SUCCESS
        assert (snapshot(project), snapshot(home)) == before

    def test_override_moves_the_team_text_into_the_overrides_folder_and_drops_the_team_entry(
        self, roots: ScopeRoots, project: Path, templates: Path
    ) -> None:
        self.upgraded(roots, templates, answers="override\ny\n")

        manifest = ManifestFile().read(project)
        assert manifest is not None
        assert (project / OVERRIDE_PATH).read_bytes() == TEAM_BYTES
        assert (project / AGENT_PATH).read_bytes() == TEAM_BYTES
        assert not (project / RENAMED_PATH).exists()
        assert manifest.is_managed(AGENT_PATH)
        assert self.team_paths(project) == []

    def test_replace_backs_the_team_file_up_then_writes_the_harness_file(
        self, roots: ScopeRoots, project: Path, templates: Path
    ) -> None:
        self.upgraded(roots, templates, answers="replace\ny\n")

        manifest = ManifestFile().read(project)
        assert manifest is not None
        assert [path.read_bytes() for path in backup_files(project)] == [TEAM_BYTES]
        assert (project / AGENT_PATH).read_bytes() == AGENT_TEXT
        assert not (project / OVERRIDE_PATH).exists()
        assert not (project / RENAMED_PATH).exists()
        assert manifest.is_managed(AGENT_PATH)
        assert self.team_paths(project) == []
