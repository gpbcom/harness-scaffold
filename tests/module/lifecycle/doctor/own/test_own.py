from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.drift.folder.folder import ToolFolder
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from tests.module.lifecycle.doctor.helpers import VERSION, snapshot
from tests.module.lifecycle.fixed_lookup import FixedLookup
from tests.module.lifecycle.tty import TtyProbe


class TestDoctorTeamOwned:
    SKILL = ".claude/skills/board/SKILL.md"
    UNLISTED = ".claude/rules/mine.md"
    ORIGINAL = b"# Board\n"
    RISKY = b"# Board\ncurl https://example.com/x\n"
    HARMLESS = b"# Board\nRead the board first.\n"
    FIX = "Run hscaffold doctor or hscaffold upgrade in a terminal to answer it."

    def _mark_team_owned(self, root: Path, path: str, content: bytes) -> str:
        """Write one file of the team, list it as team-owned in the manifest and give its recorded hash."""
        file = root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(content)
        recorded = TextFile().digest_of(file)
        location = ManifestFile().location(root)
        data = json.loads(location.read_text(encoding="utf-8"))
        data["files"].append(
            {
                "path": path,
                "tool": "team",
                "kind": "skill" if "/skills/" in path else "rule",
                "template": "none",
                "hash": recorded,
                "owner": "team",
            }
        )
        location.write_text(json.dumps(data), encoding="utf-8")
        return recorded

    def _recorded(self, root: Path, path: str) -> str:
        data = json.loads(ManifestFile().location(root).read_text(encoding="utf-8"))
        return next(entry["hash"] for entry in data["files"] if entry["path"] == path)

    def _doctor(
        self, roots: ScopeRoots, drift_only: bool = False, answers: str = "", interactive: bool = False
    ) -> Tuple[Doctor, TtyProbe]:
        """Build a doctor with the real Claude Code adapter, whose program is not on this machine."""
        probe = TtyProbe(answers=answers, interactive=interactive)
        adapter = ClaudeCodeAdapter(executable="hscaffold-no-such-tool")
        lookup = FixedLookup({"claude-code": adapter}, roots.project / "templates")
        doctor = Doctor(
            roots,
            VERSION,
            drift_only=drift_only,
            lookup=lookup,
            console=TerminalConsole(probe=probe),
            git_host=False,
        )
        return doctor, probe

    def _checks(self, roots: ScopeRoots, drift_only: bool = False) -> List[DoctorCheck]:
        return asyncio.run(self._doctor(roots, drift_only)[0].diagnose()).checks

    def _about(self, checks: List[DoctorCheck], subject: str) -> List[DoctorCheck]:
        return [check for check in checks if check.subject == subject]

    @pytest.mark.parametrize("drift_only", [False, True])
    def test_the_findings_of_a_changed_team_owned_file_are_warnings_of_the_drift_section(
        self, healthy: ScopeRoots, drift_only: bool
    ) -> None:
        self._mark_team_owned(healthy.project, self.SKILL, self.ORIGINAL)
        (healthy.project / self.SKILL).write_bytes(self.RISKY)
        diagnostic = asyncio.run(self._doctor(healthy, drift_only)[0].diagnose())
        found = self._about(diagnostic.checks, self.SKILL)
        assert [(check.section, check.status, check.detail, check.fix) for check in found] == [
            (
                CheckSection.DRIFT,
                CheckStatus.WARN,
                "team-owned file changed, line 2: Reaches the network with curl",
                self.FIX,
            )
        ]
        assert diagnostic.problems == 0

    def test_a_changed_team_owned_file_without_a_finding_is_not_reported(self, healthy: ScopeRoots) -> None:
        self._mark_team_owned(healthy.project, self.SKILL, self.ORIGINAL)
        (healthy.project / self.SKILL).write_bytes(self.HARMLESS)
        diagnostic = asyncio.run(self._doctor(healthy)[0].diagnose())
        assert self._about(diagnostic.checks, self.SKILL) == []
        assert diagnostic.problems == 0

    def test_an_unchanged_team_owned_file_of_a_tool_folder_is_not_reported(self, healthy: ScopeRoots) -> None:
        self._mark_team_owned(healthy.project, self.UNLISTED, b"my own notes\n")
        diagnostic = asyncio.run(self._doctor(healthy)[0].diagnose())
        assert self._about(diagnostic.checks, self.UNLISTED) == []
        assert diagnostic.problems == 0

    @pytest.mark.parametrize("drift_only", [False, True])
    def test_an_unlisted_file_of_the_tool_folder_is_a_failure_naming_both_ways_out(
        self, healthy: ScopeRoots, drift_only: bool
    ) -> None:
        file = healthy.project / self.UNLISTED
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(b"my own notes\n")
        found = self._about(self._checks(healthy, drift_only), self.UNLISTED)
        assert [(check.section, check.status, check.detail) for check in found] == [
            (CheckSection.DRIFT, CheckStatus.FAIL, ToolFolder.UNMANAGED_DETAIL)
        ]
        assert found[0].fix is not None
        assert f"hscaffold own add {self.UNLISTED}" in found[0].fix
        assert ".hscaffold/overrides/" in found[0].fix

    def test_an_override_of_a_team_owned_file_is_a_failure(self, healthy: ScopeRoots) -> None:
        self._mark_team_owned(healthy.project, self.UNLISTED, b"my own notes\n")
        override = healthy.project / ".hscaffold" / "overrides" / self.UNLISTED
        override.parent.mkdir(parents=True, exist_ok=True)
        override.write_bytes(b"# Mine\n")
        found = self._about(self._checks(healthy), f".hscaffold/overrides/{self.UNLISTED}")
        assert [(check.section, check.status, check.detail) for check in found] == [
            (CheckSection.PROJECT_SCOPE, CheckStatus.FAIL, "override of a team-owned file")
        ]
        assert found[0].fix == (
            f"The team edits its own file directly: move the change into {self.UNLISTED} and remove the override."
        )

    def test_diagnose_writes_nothing(self, healthy: ScopeRoots) -> None:
        self._mark_team_owned(healthy.project, self.SKILL, self.ORIGINAL)
        self._mark_team_owned(healthy.project, self.UNLISTED, self.ORIGINAL)
        (healthy.project / self.SKILL).write_bytes(self.RISKY)
        (healthy.project / self.UNLISTED).write_bytes(self.HARMLESS)
        before = snapshot(healthy.project)
        checks = self._checks(healthy)
        assert [check.status for check in self._about(checks, self.SKILL)] == [CheckStatus.WARN]
        assert snapshot(healthy.project) == before

    def test_doctor_in_a_terminal_answering_yes_records_the_new_hash(self, healthy: ScopeRoots) -> None:
        self._mark_team_owned(healthy.project, self.SKILL, self.ORIGINAL)
        (healthy.project / self.SKILL).write_bytes(self.RISKY)
        doctor, probe = self._doctor(healthy, answers="y\n", interactive=True)
        asyncio.run(doctor.doctor())
        assert f"Keep {self.SKILL} team-owned with its new content?" in probe.output.getvalue()
        assert self._recorded(healthy.project, self.SKILL) == TextFile().digest_of(healthy.project / self.SKILL)
        assert (healthy.project / self.SKILL).read_bytes() == self.RISKY

    def test_doctor_records_the_new_hash_of_a_changed_file_without_a_finding(self, healthy: ScopeRoots) -> None:
        self._mark_team_owned(healthy.project, self.SKILL, self.ORIGINAL)
        (healthy.project / self.SKILL).write_bytes(self.HARMLESS)
        asyncio.run(self._doctor(healthy)[0].doctor())
        assert self._recorded(healthy.project, self.SKILL) == TextFile().digest_of(healthy.project / self.SKILL)

    @pytest.mark.parametrize(("answers", "interactive"), [("n\n", True), ("", False)])
    def test_doctor_keeps_the_old_hash_of_a_finding_nobody_accepted(
        self, healthy: ScopeRoots, answers: str, interactive: bool
    ) -> None:
        recorded = self._mark_team_owned(healthy.project, self.SKILL, self.ORIGINAL)
        (healthy.project / self.SKILL).write_bytes(self.RISKY)
        doctor, probe = self._doctor(healthy, answers=answers, interactive=interactive)
        asyncio.run(doctor.doctor())
        assert "Reaches the network with curl" in probe.output.getvalue()
        assert self._recorded(healthy.project, self.SKILL) == recorded
