from __future__ import annotations

import logging
from typing import Dict, List

import pytest
import yaml

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.pack.generic.generic import GenericPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.exception import SELanguagePackCommandsRefusedError
from hscaffold.model.extension.pack.lack.lack import PackLack
from hscaffold.module.setup.generation.pack.set import PackSet

LINT = "      lint: {command: 'go vet ./...', working-folder: '.'}\n"
GENERIC = "  - id: generic\n    commands:\n" + LINT


class TestConfiguredPacks:
    def _config(self, languages: str) -> HarnessConfig:
        text = (
            "project:\n  name: demo\n"
            f"languages:\n{languages}"
            "git:\n  host: github\n  main-branch: main\n  development-branch: develop\n"
            "project-management:\n  tool: none\n"
            "ai-tools: []\n"
        )
        return HarnessConfigFile().validate(yaml.safe_load(text))

    def _generic(self, commands: str) -> HarnessConfig:
        return self._config("  - id: generic\n    commands:\n" + commands)

    def test_the_generic_pack_is_built_with_the_commands_of_its_entry(self) -> None:
        packs = PackSet().packs(self._config(GENERIC))
        assert len(packs) == 1
        assert isinstance(packs[0], GenericPack)
        commands = packs[0].commands("default")
        assert [(command.name, command.arguments, command.working_folder) for command in commands] == [
            ("lint", ["go", "vet", "./..."], ".")
        ]

    def test_a_command_without_a_working_folder_runs_at_the_root(self) -> None:
        pack = PackSet().packs(self._generic("      test: {command: 'go test ./...'}\n"))[0]
        assert [(command.name, command.working_folder) for command in pack.commands("default")] == [("test", ".")]

    def test_the_commands_come_in_the_order_install_format_lint_typecheck_test(self) -> None:
        commands = (
            "      test: {command: 'go test ./...'}\n"
            "      lint: {command: 'go vet ./...'}\n"
            "      install: {command: 'go mod download'}\n"
        )
        pack = PackSet().packs(self._generic(commands))[0]
        assert [command.name for command in pack.commands("default")] == ["install", "lint", "test"]

    def test_two_calls_give_new_packs_with_the_same_commands(self) -> None:
        config = self._config(GENERIC)
        pack_set = PackSet()
        first = pack_set.packs(config)[0]
        second = pack_set.packs(config)[0]
        assert first is not second
        assert first.commands("default") == second.commands("default")

    def test_the_lacks_of_a_configuration_are_the_undeclared_commands_with_their_replacement(self) -> None:
        lacks = PackSet().lacks(self._config(GENERIC))
        assert all(isinstance(lack, PackLack) for lack in lacks)
        expected: Dict[str, str] = {
            "install": "nothing is installed",
            "format": "files are left as they are",
            "typecheck": "the check is skipped",
            "test": "the check is skipped",
        }
        assert [(lack.pack, lack.command, lack.replacement) for lack in lacks] == [
            ("generic", name, replacement) for name, replacement in expected.items()
        ]
        assert all(lack.message for lack in lacks)

    def test_a_pack_with_every_command_declared_lacks_nothing(self) -> None:
        commands = "".join(f"      {name}: {{command: 'tool {name}'}}\n" for name in GenericPack.COMMAND_NAMES)
        assert PackSet().lacks(self._generic(commands)) == []

    def test_each_lack_is_logged_at_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        pack_set = PackSet()
        with caplog.at_level(logging.WARNING):
            lacks = pack_set.lacks(self._config(GENERIC))
        warnings: List[logging.LogRecord] = [
            record
            for record in caplog.records
            if record.levelno == logging.WARNING and record.name == "hscaffold.module.setup.generation.pack.set"
        ]
        assert len(warnings) == len(lacks) > 0

    @pytest.mark.parametrize(
        "languages",
        ["  - python\n", "  - typescript\n", "  - python\n  - typescript\n", "  - id: python\n    toolchain: poetry\n"],
    )
    def test_python_and_typescript_lack_nothing(self, languages: str) -> None:
        assert PackSet().lacks(self._config(languages)) == []

    def test_commands_in_the_entry_of_the_python_pack_are_refused(self) -> None:
        config = self._config("  - id: python\n    commands:\n" + LINT)
        with pytest.raises(SELanguagePackCommandsRefusedError) as raised:
            PackSet().packs(config)
        assert raised.value.EXIT_CODE == ExitCode.USAGE
