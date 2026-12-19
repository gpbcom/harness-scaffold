from __future__ import annotations

from pathlib import Path
from typing import Dict

import pytest

from hscaffold.extension.pack.generic.generic import GenericPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.language.config import LanguageConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.recognition.recognition import PackRecognition
from hscaffold.model.extension.pack.toolchain.proposal.proposal import CommandProposal


class TestGenericOperations:
    DECLARED: Dict[str, Dict[str, str]] = {
        "install": {"command": "go mod download", "working-folder": "."},
        "format": {"command": "gofmt -w .", "working-folder": "."},
        "lint": {"command": "go vet ./...", "working-folder": "."},
        "test": {"command": "go test ./...", "working-folder": "svc"},
    }

    def _pack(self) -> GenericPack:
        return GenericPack(LanguageConfig.model_validate({"id": "generic", "commands": self.DECLARED}))

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": [{"id": "generic", "commands": self.DECLARED}],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _proposal(self, name: str, command: str, line: int = 1) -> CommandProposal:
        return CommandProposal.model_validate(
            {"name": name, "command": command, "working_folder": ".", "file": "Makefile", "line": line}
        )

    def test_the_operations_without_a_toolchain_give_nothing(self) -> None:
        pack = self._pack()
        assert pack.skeleton(self._config(), ["app"]) == []
        assert pack.rules() == []
        assert pack.config_files() == []
        assert pack.read_settings(Path("settings.json")) == []
        assert pack.scan("main.go", "package main") == []

    @pytest.mark.parametrize("kind", ["planner", "worker", "reviewer", "coding", ""])
    def test_no_kind_of_agent_gets_instructions(self, kind: str) -> None:
        assert self._pack().agent_instructions(kind) == []

    def test_the_checks_of_a_changed_path_are_the_declared_checks(self) -> None:
        commands = self._pack().checks(["main.go"])
        assert [command.name for command in commands] == ["lint", "test"]
        assert [command.arguments for command in commands] == [["go", "vet", "./..."], ["go", "test", "./..."]]

    def test_no_changed_path_gives_no_check(self) -> None:
        assert self._pack().checks([]) == []

    def test_a_hook_runs_no_command(self) -> None:
        assert self._pack().hook_commands("main.go") == []

    def test_the_ci_steps_are_the_declared_commands_without_format(self) -> None:
        assert self._pack().ci_steps(self._config()) == [
            CiStep(name="install", arguments=["go", "mod", "download"], working_folder="."),
            CiStep(name="lint", arguments=["go", "vet", "./..."], working_folder="."),
            CiStep(name="test", arguments=["go", "test", "./..."], working_folder="svc"),
        ]

    def test_a_bare_pack_has_no_ci_step(self) -> None:
        assert GenericPack().ci_steps(self._config()) == []

    @pytest.mark.parametrize(("marker", "manager"), [("go.mod", "go"), ("Cargo.toml", "cargo")])
    def test_a_marker_file_is_recognised(self, tmp_path: Path, marker: str, manager: str) -> None:
        (tmp_path / marker).write_text("", encoding="utf-8")
        assert GenericPack().recognise(tmp_path) == PackRecognition(folders=["."], package_manager=manager)

    def test_an_empty_folder_gives_nothing_and_stays_empty(self, tmp_path: Path) -> None:
        assert GenericPack().recognise(tmp_path) is None
        assert list(tmp_path.iterdir()) == []

    def test_an_empty_folder_proposes_no_command(self, tmp_path: Path) -> None:
        assert GenericPack().propose_commands(tmp_path) == []

    def test_confirmed_proposals_become_the_entry(self, tmp_path: Path) -> None:
        entry = GenericPack().entry([self._proposal("lint", "go vet ./..."), self._proposal("test", "go test ./...")])
        assert entry == LanguageConfig.model_validate(
            {
                "id": "generic",
                "commands": {
                    "lint": {"command": "go vet ./...", "working-folder": "."},
                    "test": {"command": "go test ./...", "working-folder": "."},
                },
            }
        )
        assert list(tmp_path.iterdir()) == []

    def test_the_first_proposal_is_kept_for_a_name_given_twice(self) -> None:
        entry = GenericPack().entry([self._proposal("lint", "go vet ./...", 1), self._proposal("lint", "make lint", 2)])
        assert entry == LanguageConfig.model_validate(
            {"id": "generic", "commands": {"lint": {"command": "go vet ./...", "working-folder": "."}}}
        )

    def test_no_proposal_gives_the_bare_entry(self) -> None:
        assert GenericPack().entry([]) == LanguageConfig(id="generic")
