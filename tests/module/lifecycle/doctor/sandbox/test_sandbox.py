from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

import pytest
import yaml

from hscaffold.extension.adapter.ai.claude.sandbox.sandbox import ClaudeCodeSandbox
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.sandbox.sandbox import SandboxCheck
from tests.module.lifecycle.doctor.helpers import HARNESS_YAML, snapshot


def _roots(tmp_path: Path) -> ScopeRoots:
    roots = ScopeRoots(project=tmp_path / "project", home=tmp_path / "home")
    roots.project.mkdir()
    roots.home.mkdir()
    return roots


def _config(
    ai_tools: Optional[List[Dict[str, str]]] = None,
    requirement: Optional[str] = None,
) -> HarnessConfig:
    data = yaml.safe_load(HARNESS_YAML)
    if ai_tools is not None:
        data["ai-tools"] = ai_tools
    if requirement is not None:
        data["orchestrator"] = {"sandbox": requirement}
    return HarnessConfig.model_validate(data)


def _sandbox(tmp_path: Path, available: bool, platform: str = "linux") -> ClaudeCodeSandbox:
    folder = tmp_path / "programs"
    folder.mkdir(exist_ok=True)
    if available:
        for name in ("bwrap", "socat"):
            program = folder / name
            program.write_text("", encoding="utf-8")
            program.chmod(0o755)
    return ClaudeCodeSandbox(platform=platform, search_path=str(folder))


def _settings(root: Path, name: str, enabled: bool) -> None:
    (root / ".claude").mkdir(exist_ok=True)
    (root / ".claude" / name).write_text(json.dumps({"sandbox": {"enabled": enabled}}), encoding="utf-8")


def _line(status: CheckStatus, detail: str, fix: Optional[str] = None) -> DoctorCheck:
    return DoctorCheck(
        section=CheckSection.PROJECT_SCOPE, status=status, subject=SandboxCheck.SUBJECT, detail=detail, fix=fix
    )


class TestSandboxCheck:
    def test_the_subject_and_the_texts_say_what_the_doctor_found(self) -> None:
        assert SandboxCheck.SUBJECT == "sandbox"
        assert SandboxCheck.ON_DETAIL == "on in your own Claude Code sessions"
        assert SandboxCheck.OFF_DETAIL == "off in your own Claude Code sessions"
        assert "docs/manual/f03-harness-lifecycle.md" in SandboxCheck.OFF_FIX
        assert "sandbox" in SandboxCheck.OFF_FIX.lower()
        assert "orchestrator.sandbox: required" in SandboxCheck.REFUSED_DETAIL
        for word in ("bubblewrap", "socat", "WSL2"):
            assert word in SandboxCheck.UNAVAILABLE_FIX

    def test_it_uses_the_sandbox_it_is_given(self, tmp_path: Path) -> None:
        sandbox = _sandbox(tmp_path, available=True)
        assert SandboxCheck(_roots(tmp_path), _config(), sandbox).sandbox is sandbox

    def test_it_makes_its_own_sandbox_when_it_is_given_none(self, tmp_path: Path) -> None:
        assert isinstance(SandboxCheck(_roots(tmp_path), _config()).sandbox, ClaudeCodeSandbox)

    @pytest.mark.parametrize(
        "ai_tools",
        [[], [{"id": "codex", "scope": "project"}], [{"id": "claude-code", "scope": "global"}]],
        ids=["no-tool", "another-tool", "claude-code-in-the-global-scope"],
    )
    def test_a_project_without_claude_code_has_no_sandbox_line(
        self, tmp_path: Path, ai_tools: List[Dict[str, str]]
    ) -> None:
        check = SandboxCheck(_roots(tmp_path), _config(ai_tools=ai_tools), _sandbox(tmp_path, available=False))
        assert check.checks() == []

    def test_an_available_sandbox_gives_only_the_interactive_line(self, tmp_path: Path) -> None:
        check = SandboxCheck(_roots(tmp_path), _config(), _sandbox(tmp_path, available=True))
        assert check.checks() == [_line(CheckStatus.INFO, SandboxCheck.OFF_DETAIL, SandboxCheck.OFF_FIX)]

    def test_a_required_sandbox_that_is_available_adds_no_line(self, tmp_path: Path) -> None:
        check = SandboxCheck(_roots(tmp_path), _config(requirement="required"), _sandbox(tmp_path, available=True))
        assert check.checks() == [_line(CheckStatus.INFO, SandboxCheck.OFF_DETAIL, SandboxCheck.OFF_FIX)]

    @pytest.mark.parametrize("platform", ["linux", "win32"])
    def test_an_unavailable_sandbox_is_an_information_line_before_the_interactive_one(
        self, tmp_path: Path, platform: str
    ) -> None:
        sandbox = _sandbox(tmp_path, available=False, platform=platform)
        assert SandboxCheck(_roots(tmp_path), _config(), sandbox).checks() == [
            _line(CheckStatus.INFO, SandboxCheck.UNAVAILABLE_DETAIL, SandboxCheck.UNAVAILABLE_FIX),
            _line(CheckStatus.INFO, SandboxCheck.OFF_DETAIL, SandboxCheck.OFF_FIX),
        ]

    def test_an_unavailable_sandbox_that_is_required_is_a_failure(self, tmp_path: Path) -> None:
        check = SandboxCheck(_roots(tmp_path), _config(requirement="required"), _sandbox(tmp_path, available=False))
        assert check.checks() == [
            _line(CheckStatus.FAIL, SandboxCheck.REFUSED_DETAIL, SandboxCheck.UNAVAILABLE_FIX),
            _line(CheckStatus.INFO, SandboxCheck.OFF_DETAIL, SandboxCheck.OFF_FIX),
        ]

    def test_the_interactive_line_is_on_when_the_user_settings_turn_the_sandbox_on(self, tmp_path: Path) -> None:
        roots = _roots(tmp_path)
        _settings(roots.home, "settings.json", enabled=True)
        check = SandboxCheck(roots, _config(), _sandbox(tmp_path, available=True))
        assert check.checks() == [_line(CheckStatus.INFO, SandboxCheck.ON_DETAIL)]

    def test_the_interactive_line_is_off_when_the_user_settings_turn_the_sandbox_off(self, tmp_path: Path) -> None:
        roots = _roots(tmp_path)
        _settings(roots.home, "settings.json", enabled=False)
        check = SandboxCheck(roots, _config(), _sandbox(tmp_path, available=True))
        assert check.checks() == [_line(CheckStatus.INFO, SandboxCheck.OFF_DETAIL, SandboxCheck.OFF_FIX)]

    def test_the_local_settings_of_the_project_win_over_the_user_settings(self, tmp_path: Path) -> None:
        roots = _roots(tmp_path)
        _settings(roots.home, "settings.json", enabled=True)
        _settings(roots.project, "settings.local.json", enabled=False)
        check = SandboxCheck(roots, _config(), _sandbox(tmp_path, available=True))
        assert check.checks() == [_line(CheckStatus.INFO, SandboxCheck.OFF_DETAIL, SandboxCheck.OFF_FIX)]

    @pytest.mark.parametrize("available", [True, False])
    def test_no_file_is_written(self, tmp_path: Path, available: bool) -> None:
        roots = _roots(tmp_path)
        _settings(roots.home, "settings.json", enabled=True)
        check = SandboxCheck(roots, _config(), _sandbox(tmp_path, available=available))
        before = (snapshot(roots.project), snapshot(roots.home))
        check.checks()
        assert (snapshot(roots.project), snapshot(roots.home)) == before
