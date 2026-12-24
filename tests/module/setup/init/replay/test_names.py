from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Set

import pytest
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.exception import SERegistryUnknownNameError
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.language.exception import SELanguageConfigUnknownToolchain
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.module.setup.init.replay.exception import SESetupReplayUnknownNameError
from hscaffold.module.setup.init.replay.replay import SetupReplay
from tests.module.setup.init.replay.stand_in_registry import StandInRegistry


def a_replay(folder: Path, hidden: Optional[Set[RegistryKind]] = None) -> SetupReplay:
    registry = StandInRegistry(hidden) if hidden else None
    return SetupReplay(folder, folder / "harness.yaml", registry=registry)


class TestReplayNames:
    def _config(
        self,
        languages: Optional[List[JsonValue]] = None,
        tools: Optional[List[str]] = None,
        host: str = "github",
        tool: str = "none",
    ) -> HarnessConfig:
        management: Dict[str, JsonValue] = {"tool": tool}
        if tool == "jira":
            management = {"tool": "jira", "site": "https://acme.atlassian.net", "project": "PRJ"}
        names = tools if tools is not None else ["claude-code"]
        return HarnessConfigFile().validate(
            {
                "project": {"name": "acme-api"},
                "languages": languages if languages is not None else ["python"],
                "git": {"host": host, "main-branch": "main", "development-branch": "develop"},
                "project-management": management,
                "ai-tools": [{"id": name, "scope": "project"} for name in names],
                "modules": {"qa": False},
            }
        )

    def test_a_bare_python_id_passes_and_writes_nothing(self, tmp_path: Path) -> None:
        toolchains = a_replay(tmp_path).check_names(self._config())
        assert [item.pack_id for item in toolchains] == ["python"]
        assert toolchains[0].toolchains
        assert list(tmp_path.iterdir()) == []

    def test_a_toolchain_the_pack_declares_passes(self, tmp_path: Path) -> None:
        toolchains = a_replay(tmp_path).check_names(self._config(languages=[{"id": "python", "toolchain": "poetry"}]))
        assert "poetry" in toolchains[0].toolchains

    def test_a_toolchain_the_pack_does_not_declare_is_refused(self, tmp_path: Path) -> None:
        config = self._config(languages=[{"id": "python", "toolchain": "maven"}])
        with pytest.raises(SELanguageConfigUnknownToolchain) as raised:
            a_replay(tmp_path).check_names(config)
        assert raised.value.EXIT_CODE == ExitCode.USAGE

    def test_a_language_no_package_installs_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SESetupReplayUnknownNameError) as raised:
            a_replay(tmp_path).check_names(self._config(languages=["cobol"]))
        assert "languages" in raised.value.cause
        assert "'cobol'" in raised.value.cause
        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert isinstance(raised.value.__cause__, SERegistryUnknownNameError)

    def test_an_ai_tool_no_package_installs_is_refused(self, tmp_path: Path) -> None:
        replay = a_replay(tmp_path, {RegistryKind.AI_TOOL})
        with pytest.raises(SESetupReplayUnknownNameError) as raised:
            replay.check_names(self._config())
        assert "ai-tools" in raised.value.cause
        assert "claude-code" in raised.value.cause
        assert isinstance(raised.value.__cause__, SERegistryUnknownNameError)

    def test_the_git_host_and_the_management_tool_are_not_looked_up(self, tmp_path: Path) -> None:
        replay = a_replay(tmp_path, {RegistryKind.GIT_HOST, RegistryKind.PM_TOOL})
        toolchains = replay.check_names(self._config(host="github", tool="jira"))
        assert [item.pack_id for item in toolchains] == ["python"]
