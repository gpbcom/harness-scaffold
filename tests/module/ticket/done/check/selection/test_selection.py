from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.ticket.done.pack.pack import DonePack
from hscaffold.model.module.ticket.done.step.step import DoneStep
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.ticket.done.check.selection.selection import DoneSelection
from tests.contract.language.pack.fake.pack import FakeLanguagePack


class TestSelection:
    def a_config(self, *languages: Union[str, Dict[str, str]]) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": list(languages),
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def of(self, packs: List[DonePack], pack: str) -> List[DoneStep]:
        return next(item.steps for item in packs if item.pack == pack)

    def names(self, packs: List[DonePack], pack: str) -> List[str]:
        return [step.name for step in self.of(packs, pack)]

    def lines(self, packs: List[DonePack], pack: str) -> List[List[str]]:
        return [list(step.command.arguments) for step in self.of(packs, pack)]

    def test_a_typescript_project_gets_the_pnpm_steps_in_order(self, tmp_path: Path) -> None:
        steps = DoneSelection().select(self.a_config("typescript"), ["src/main.ts"], tmp_path)
        assert self.names(steps, "typescript") == [
            "typescript-install",
            "typescript-lint",
            "typescript-typecheck",
            "typescript-test",
        ]
        assert self.lines(steps, "typescript") == [
            ["pnpm", "install"],
            ["pnpm", "run", "lint"],
            ["pnpm", "run", "typecheck"],
            ["pnpm", "run", "test"],
        ]

    def test_the_npm_toolchain_gets_the_npm_command_lines(self, tmp_path: Path) -> None:
        config = self.a_config({"id": "typescript", "toolchain": "npm"})
        steps = DoneSelection().select(config, ["src/main.ts"], tmp_path)
        assert self.names(steps, "typescript") == [
            "typescript-install",
            "typescript-lint",
            "typescript-typecheck",
            "typescript-test",
        ]
        assert self.lines(steps, "typescript") == [
            ["npm", "install"],
            ["npm", "run", "lint"],
            ["npm", "run", "typecheck"],
            ["npm", "run", "test"],
        ]

    def test_a_python_project_gets_the_uv_steps_in_order(self, tmp_path: Path) -> None:
        steps = DoneSelection().select(self.a_config("python"), ["src/demo/a.py"], tmp_path)
        assert self.names(steps, "python") == ["python-install", "python-lint", "python-typecheck", "python-test"]
        assert self.lines(steps, "python")[0] == ["uv", "sync"]
        assert self.lines(steps, "python")[1][:3] == ["uv", "run", "ruff"]

    def test_the_poetry_toolchain_gets_the_poetry_command_lines(self, tmp_path: Path) -> None:
        config = self.a_config({"id": "python", "toolchain": "poetry"})
        steps = DoneSelection().select(config, ["src/demo/a.py"], tmp_path)
        assert self.names(steps, "python") == ["python-install", "python-lint", "python-typecheck", "python-test"]
        assert self.lines(steps, "python")[0] == ["poetry", "install"]
        assert all(line[0] == "poetry" for line in self.lines(steps, "python"))

    @pytest.mark.parametrize("pack", ["python", "typescript"])
    def test_a_readme_alone_selects_nothing_and_no_install(self, tmp_path: Path, pack: str) -> None:
        steps = DoneSelection().select(self.a_config(pack), ["README.md"], tmp_path)
        assert steps == [DonePack(pack=pack, steps=[])]

    def test_the_declared_check_of_a_pack_is_used_as_it_is(self, tmp_path: Path) -> None:
        class FakePackSet(PackSet):
            def packs(self, config: HarnessConfig) -> List[LanguagePack]:
                return [FakeLanguagePack()]

        steps = DoneSelection(FakePackSet()).select(self.a_config("python"), ["a.fake"], tmp_path)
        assert self.names(steps, "fake") == ["fake-install", "fake-lint"]
        assert self.lines(steps, "fake")[1] == ["fake-pm", "lint"]

    def test_the_pack_order_is_that_of_the_configuration(self, tmp_path: Path) -> None:
        steps = DoneSelection().select(self.a_config("typescript", "python"), [], tmp_path)
        assert [item.pack for item in steps] == ["typescript", "python"]

    def test_a_pack_with_an_existing_folder_receives_the_paths_below_it(self, tmp_path: Path) -> None:
        (tmp_path / "python").mkdir()
        changed = ["python/src/a.py", "python/main.ts"]
        steps = DoneSelection().select(self.a_config("python", "typescript"), changed, tmp_path)
        assert self.names(steps, "python")[0].startswith("python-install")
        assert all(step.folder == "python" for step in self.of(steps, "python"))
        assert self.of(steps, "typescript")[0].folder == "."

    def test_a_pack_with_an_existing_folder_ignores_paths_outside_it(self, tmp_path: Path) -> None:
        (tmp_path / "python").mkdir()
        steps = DoneSelection().select(self.a_config("python", "typescript"), ["other/a.py"], tmp_path)
        assert self.of(steps, "python") == []

    def test_a_pack_without_its_folder_works_on_the_root_with_every_path(self, tmp_path: Path) -> None:
        steps = DoneSelection().select(self.a_config("python", "typescript"), ["src/a.py", "web/main.ts"], tmp_path)
        assert all(step.folder == "." for item in steps for step in item.steps)
        assert self.names(steps, "python")[1:] == ["python-lint", "python-typecheck", "python-test"]
        assert self.names(steps, "typescript")[1:] == [
            "typescript-lint",
            "typescript-typecheck",
            "typescript-test",
        ]

    def test_the_selection_takes_a_default_pack_set(self) -> None:
        selection: Optional[DoneSelection] = DoneSelection(None)
        assert selection is not None
        assert DoneSelection.CHECK_NAMES == ("lint", "typecheck", "test")
        assert DoneSelection.INSTALL == "install"
