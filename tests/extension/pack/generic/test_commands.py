from __future__ import annotations

from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.extension.pack.generic.generic import GenericPack
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.language.config import LanguageConfig
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.exception import SELanguagePackToolchainUnknownError
from hscaffold.model.extension.pack.lack.lack import PackLack


class TestGenericCommands:
    DECLARED: Dict[str, JsonValue] = {
        "test": {"command": "go test ./...", "working-folder": "svc"},
        "install": {"command": "go mod download", "working-folder": "."},
        "lint": {"command": "go vet ./...", "working-folder": "."},
    }
    REPLACEMENTS = {
        "install": "nothing is installed",
        "format": "files are left as they are",
        "lint": "the check is skipped",
        "typecheck": "the check is skipped",
        "test": "the check is skipped",
    }

    def _entry(self) -> LanguageConfig:
        return LanguageConfig.model_validate({"id": "generic", "commands": self.DECLARED})

    def _pack(self) -> GenericPack:
        return GenericPack(self._entry())

    def _config(self, entry: Dict[str, JsonValue]) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": [entry],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def test_declared_commands_come_in_the_order_of_the_interface(self) -> None:
        names = [command.name for command in self._pack().commands("default")]
        assert names == ["install", "lint", "test"]
        assert names == [name for name in LanguagePack.COMMAND_NAMES if name in names]

    def test_each_command_has_its_arguments_and_working_folder(self) -> None:
        commands = {command.name: command for command in self._pack().commands("default")}
        assert commands["install"].arguments == ["go", "mod", "download"]
        assert commands["lint"].arguments == ["go", "vet", "./..."]
        assert commands["test"].arguments == ["go", "test", "./..."]
        assert commands["test"].working_folder == "svc"
        assert commands["lint"].working_folder == "."

    def test_install_and_test_are_heavy_while_lint_is_light(self) -> None:
        classes = {command.name: command.cost_class for command in self._pack().commands("default")}
        assert classes == {"install": CostClass.HEAVY, "lint": CostClass.LIGHT, "test": CostClass.HEAVY}

    def test_an_undeclared_command_is_left_out_of_the_commands(self) -> None:
        names = [command.name for command in self._pack().commands("default")]
        assert "format" not in names
        assert "typecheck" not in names

    def test_an_undeclared_command_is_named_by_lacks_with_its_replacement(self) -> None:
        assert self._pack().lacks() == [
            PackLack(
                pack="generic",
                command=name,
                replacement=self.REPLACEMENTS[name],
                message=f"The generic pack has no {name} command in harness.yaml: {self.REPLACEMENTS[name]}.",
            )
            for name in ["format", "typecheck"]
        ]

    @pytest.mark.parametrize("pack", [GenericPack(), GenericPack(LanguageConfig(id="generic"))])
    def test_a_bare_entry_lacks_all_five_commands(self, pack: GenericPack) -> None:
        lacks: List[PackLack] = pack.lacks()
        assert [lack.command for lack in lacks] == list(LanguagePack.COMMAND_NAMES)
        assert [lack.replacement for lack in lacks] == [self.REPLACEMENTS[name] for name in LanguagePack.COMMAND_NAMES]
        assert pack.commands("default") == []

    @pytest.mark.parametrize("toolchain", ["poetry", "Default", ""])
    def test_an_unknown_toolchain_is_refused(self, toolchain: str) -> None:
        with pytest.raises(SELanguagePackToolchainUnknownError):
            self._pack().commands(toolchain)

    def test_configured_reads_the_entry_of_the_configuration(self) -> None:
        pack = GenericPack()
        entry: Dict[str, JsonValue] = {"id": "generic", "commands": self.DECLARED}
        configured = pack.configured(self._config(entry))
        assert isinstance(configured, GenericPack)
        assert [command.name for command in configured.commands("default")] == ["install", "lint", "test"]

    def test_configured_leaves_the_first_pack_unchanged(self) -> None:
        pack = GenericPack()
        configured = pack.configured(self._config({"id": "generic", "commands": self.DECLARED}))
        assert configured is not pack
        assert pack.declared is None
        assert pack.commands("default") == []

    def test_configured_without_an_entry_for_the_pack_declares_nothing(self) -> None:
        configured = GenericPack().configured(self._config({"id": "python"}))
        assert isinstance(configured, GenericPack)
        assert configured.commands("default") == []
