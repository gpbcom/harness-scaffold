from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand
from hscaffold.model.module.ticket.done.pack.pack import DonePack
from hscaffold.model.module.ticket.done.step.step import DoneStep
from hscaffold.module.ticket.done.check.convention.convention import ConventionSelection


class TestConventionSelection:
    def a_step(
        self,
        name: str,
        arguments: List[str],
        pack: str = "python",
        folder: str = ".",
        working_folder: str = ".",
        cost_class: CostClass = CostClass.LIGHT,
    ) -> DoneStep:
        command = ToolchainCommand(name=name, arguments=arguments, working_folder=working_folder, cost_class=cost_class)
        return DoneStep(pack=pack, folder=folder, command=command)

    def a_pack(self, pack: str = "python", folder: str = ".") -> DonePack:
        return DonePack(
            pack=pack,
            steps=[
                self.a_step("install", ["uv", "sync"], pack=pack, folder=folder),
                self.a_step("lint", ["ruff", "check"], pack=pack, folder=folder),
                self.a_step("test", ["pytest", "-q"], pack=pack, folder=folder, cost_class=CostClass.HEAVY),
            ],
        )

    def a_suite(self, tree: Path, folder: str = ".") -> None:
        (tree / folder / "tests" / "convention").mkdir(parents=True)

    def test_a_pack_with_a_convention_suite_gets_its_install_then_the_convention_step(self, tmp_path: Path) -> None:
        self.a_suite(tmp_path)
        item = self.a_pack()

        [result] = ConventionSelection().select([item], tmp_path)

        assert result.steps == [
            item.steps[0],
            self.a_step("convention", ["pytest", "-q", "tests/convention"], cost_class=CostClass.HEAVY),
        ]

    def test_the_convention_step_keeps_the_folder_and_working_folder_of_the_test_step(self, tmp_path: Path) -> None:
        self.a_suite(tmp_path, "backend")
        test = self.a_step("test", ["pytest"], folder="backend", working_folder="service", cost_class=CostClass.HEAVY)

        [result] = ConventionSelection().select([DonePack(pack="python", steps=[test])], tmp_path)

        assert result.steps == [
            self.a_step(
                "convention",
                ["pytest", "tests/convention"],
                folder="backend",
                working_folder="service",
                cost_class=CostClass.HEAVY,
            )
        ]

    def test_every_install_step_comes_first_in_its_order(self, tmp_path: Path) -> None:
        self.a_suite(tmp_path)
        first = self.a_step("install", ["uv", "sync"])
        test = self.a_step("test", ["pytest"])
        second = self.a_step("install", ["uv", "pip", "check"], working_folder="tools")

        [result] = ConventionSelection().select([DonePack(pack="python", steps=[first, test, second])], tmp_path)

        assert result.steps == [first, second, self.a_step("convention", ["pytest", "tests/convention"])]

    def test_a_pack_without_a_convention_folder_gets_no_step(self, tmp_path: Path) -> None:
        (tmp_path / "tests").mkdir()

        assert ConventionSelection().select([self.a_pack()], tmp_path) == [DonePack(pack="python")]

    def test_a_convention_suite_that_is_a_file_gives_no_step(self, tmp_path: Path) -> None:
        (tmp_path / "tests").mkdir()
        (tmp_path / "tests" / "convention").write_text("", encoding="utf-8")

        assert ConventionSelection().select([self.a_pack()], tmp_path) == [DonePack(pack="python")]

    @pytest.mark.parametrize("names", [[], ["install", "lint"]])
    def test_a_pack_without_a_test_step_gets_no_step(self, tmp_path: Path, names: List[str]) -> None:
        self.a_suite(tmp_path)
        item = DonePack(pack="python", steps=[self.a_step(name, [name]) for name in names])

        assert ConventionSelection().select([item], tmp_path) == [DonePack(pack="python")]

    def test_the_result_holds_one_pack_for_each_input_in_order(self, tmp_path: Path) -> None:
        self.a_suite(tmp_path, "backend")
        items = [
            self.a_pack("typescript", folder="frontend"),
            self.a_pack("python", folder="backend"),
            DonePack(pack="go"),
        ]

        result = ConventionSelection().select(items, tmp_path)

        assert [item.pack for item in result] == ["typescript", "python", "go"]
        assert [[step.command.name for step in item.steps] for item in result] == [
            [],
            ["install", "convention"],
            [],
        ]

    @pytest.mark.parametrize(("suite_folder", "names"), [("backend", ["install", "convention"]), (".", [])])
    def test_a_pack_in_a_sub_folder_looks_for_the_suite_in_that_folder(
        self, tmp_path: Path, suite_folder: str, names: List[str]
    ) -> None:
        self.a_suite(tmp_path, suite_folder)

        [result] = ConventionSelection().select([self.a_pack(folder="backend")], tmp_path)

        assert [step.command.name for step in result.steps] == names
