from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.exceptions.enums import ExitCode
from hscaffold.models.language_packs.enums import CostClass
from hscaffold.models.language_packs.exceptions import SELanguagePackToolchainUnknownError
from hscaffold.models.language_packs.toolchain_commands.toolchain_command import ToolchainCommand
from hscaffold.packs.language_pack import LanguagePack
from hscaffold.packs.python.python import PythonPack


class TestPythonPackCommands:
    EXPECTED = {
        "default": [
            ["uv", "sync"],
            ["uv", "run", "ruff", "format"],
            ["uv", "run", "ruff", "check"],
            ["uv", "run", "mypy"],
            ["uv", "run", "pytest"],
        ],
        "poetry": [
            ["poetry", "install"],
            ["poetry", "run", "ruff", "format"],
            ["poetry", "run", "ruff", "check"],
            ["poetry", "run", "mypy"],
            ["poetry", "run", "pytest"],
        ],
    }

    def _pack(self) -> PythonPack:
        return PythonPack()

    @pytest.mark.parametrize("toolchain", ["default", "poetry"])
    def test_the_names_come_in_the_order_of_the_interface(self, toolchain: str) -> None:
        names = [command.name for command in self._pack().commands(toolchain)]
        assert names == list(LanguagePack.COMMAND_NAMES)

    @pytest.mark.parametrize("toolchain", ["default", "poetry"])
    def test_each_toolchain_gives_its_own_arguments(self, toolchain: str) -> None:
        arguments = [command.arguments for command in self._pack().commands(toolchain)]
        assert arguments == self.EXPECTED[toolchain]

    @pytest.mark.parametrize("toolchain", ["default", "poetry"])
    def test_every_command_runs_in_the_root_folder(self, toolchain: str) -> None:
        folders = {command.working_folder for command in self._pack().commands(toolchain)}
        assert folders == {"."}

    @pytest.mark.parametrize("toolchain", ["default", "poetry"])
    def test_install_typecheck_and_test_are_heavy_while_format_and_lint_are_light(self, toolchain: str) -> None:
        classes = {command.name: command.cost_class for command in self._pack().commands(toolchain)}
        assert classes == {
            "install": CostClass.HEAVY,
            "format": CostClass.LIGHT,
            "lint": CostClass.LIGHT,
            "typecheck": CostClass.HEAVY,
            "test": CostClass.HEAVY,
        }

    @pytest.mark.parametrize("toolchain", ["default", "poetry"])
    def test_every_item_is_a_toolchain_command(self, toolchain: str) -> None:
        commands = self._pack().commands(toolchain)
        assert all(isinstance(command, ToolchainCommand) for command in commands)

    @pytest.mark.parametrize("toolchain", ["default", "poetry"])
    def test_two_calls_give_equal_lists(self, toolchain: str) -> None:
        pack = self._pack()
        assert pack.commands(toolchain) == pack.commands(toolchain)

    def test_each_described_toolchain_is_accepted(self) -> None:
        pack = self._pack()
        for toolchain in pack.describe().toolchains:
            assert len(pack.commands(toolchain)) == len(LanguagePack.COMMAND_NAMES)

    @pytest.mark.parametrize("toolchain", ["pip", "Default", ""])
    def test_an_undeclared_toolchain_is_refused_with_the_declared_names(self, toolchain: str) -> None:
        with pytest.raises(SELanguagePackToolchainUnknownError) as raised:
            self._pack().commands(toolchain)
        error = raised.value
        assert error.pack_id == "python"
        assert repr(toolchain) in error.cause
        assert "default" in error.action
        assert "poetry" in error.action
        assert error.EXIT_CODE == ExitCode.USAGE
