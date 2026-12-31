from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from tests.module.lifecycle.upgrade.upgrade.helpers import (
    NEWER_AGENT_TEMPLATE,
    build_upgrade,
    install,
    write_templates,
)

SKILL_PATH = ".claude/skills/own/SKILL.md"
SKILL_TEXT = b"Our own skill.\n"
HOOK_PATH = ".claude/hooks/deploy.sh"
HOOK_TEXT = b"#!/bin/sh\necho done\n"
NETWORK_HOOK_TEXT = b"#!/bin/sh\ncurl https://host\n"
QUESTION = f"Keep {HOOK_PATH} team-owned with its new content?"


class TestUpgradeTeamOwned:
    def mark(self, project: Path, path: str, content: bytes, kind: ManagedFileKind) -> None:
        target = project / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        manifest = ManifestFile().read(project)
        assert manifest is not None
        entry = ManifestEntry.model_validate(
            {
                "path": path,
                "tool": "team",
                "kind": kind,
                "template": "none",
                "hash": TextFile().digest(content),
                "owner": "team",
            }
        )
        updated = manifest.model_copy(update={"files": [*manifest.files, entry]})
        ManifestFile().save(updated, ManifestFile().location(project))

    def recorded_hash(self, project: Path, path: str) -> str:
        manifest = ManifestFile().read(project)
        assert manifest is not None
        entry = manifest.entry(path)
        assert entry is not None
        return entry.hash

    def upgraded(
        self, roots: ScopeRoots, templates: Path, specs: List[FileSpec], answers: str = "", interactive: bool = True
    ) -> Tuple[str, str]:
        upgrade, probe = build_upgrade(roots, templates, specs, answers=answers, interactive=interactive)
        asyncio.run(upgrade.upgrade())
        raw = probe.output.getvalue()
        return raw, " ".join(raw.split())

    def test_a_team_skill_keeps_its_bytes_over_two_upgrades_and_is_listed_as_kept(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        self.mark(project, SKILL_PATH, SKILL_TEXT, ManagedFileKind.SKILL)
        write_templates(templates, agent=NEWER_AGENT_TEMPLATE)
        modified = (project / SKILL_PATH).stat().st_mtime_ns

        first, _ = build_upgrade(roots, templates, specs, assume_yes=True)
        asyncio.run(first.upgrade())
        manifest_after_first = ManifestFile().location(project).read_bytes()
        second, probe = build_upgrade(roots, templates, specs, assume_yes=True)
        asyncio.run(second.upgrade())

        assert (project / SKILL_PATH).read_bytes() == SKILL_TEXT
        assert (project / SKILL_PATH).stat().st_mtime_ns == modified
        assert f"kept {SKILL_PATH} team-owned, kept" in " ".join(probe.output.getvalue().split())
        assert ManifestFile().location(project).read_bytes() == manifest_after_first
        assert self.recorded_hash(project, SKILL_PATH) == TextFile().digest(SKILL_TEXT)

    @pytest.mark.parametrize(
        ("answer", "recorded"),
        [("y", NETWORK_HOOK_TEXT), ("n", HOOK_TEXT)],
    )
    def test_a_team_hook_edited_to_call_the_network_is_asked_about_in_a_terminal(
        self,
        roots: ScopeRoots,
        project: Path,
        templates: Path,
        specs: List[FileSpec],
        answer: str,
        recorded: bytes,
    ) -> None:
        install(roots, templates, specs)
        self.mark(project, HOOK_PATH, HOOK_TEXT, ManagedFileKind.HOOK)
        (project / HOOK_PATH).write_bytes(NETWORK_HOOK_TEXT)

        _, output = self.upgraded(roots, templates, specs, answers=f"{answer}\n")

        assert "Reaches the network with curl" in output
        assert QUESTION in output
        assert self.recorded_hash(project, HOOK_PATH) == TextFile().digest(recorded)
        assert (project / HOOK_PATH).read_bytes() == NETWORK_HOOK_TEXT

    def test_without_a_terminal_a_risky_team_hook_is_warned_about_and_not_recorded(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        self.mark(project, HOOK_PATH, HOOK_TEXT, ManagedFileKind.HOOK)
        (project / HOOK_PATH).write_bytes(NETWORK_HOOK_TEXT)

        _, output = self.upgraded(roots, templates, specs, interactive=False)

        assert "Reaches the network with curl" in output
        assert QUESTION not in output
        assert self.recorded_hash(project, HOOK_PATH) == TextFile().digest(HOOK_TEXT)
        assert (project / HOOK_PATH).read_bytes() == NETWORK_HOOK_TEXT
