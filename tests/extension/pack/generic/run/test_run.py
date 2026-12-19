from __future__ import annotations

import asyncio
import shlex
import sys
from pathlib import Path
from typing import ClassVar, Dict, Tuple

import pytest
import yaml

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory
from hscaffold.module.setup.generation.pack.set import PackSet
from tests.e2e.generation.helpers import write_config

SCRIPT = """\
import sys
from pathlib import Path

Path(sys.argv[1] + ".ran").write_text(str(Path.cwd()), encoding="utf-8")
sys.exit(int(sys.argv[2]))
"""


class TestGenericRun:
    FOLDERS: ClassVar[Dict[str, str]] = {
        "install": ".",
        "format": "sub",
        "lint": ".",
        "typecheck": "sub",
        "test": "sub",
    }
    CODES: ClassVar[Dict[str, int]] = {"install": 0, "format": 0, "lint": 0, "typecheck": 0, "test": 3}

    def _project(self, tmp_path: Path) -> Path:
        project = tmp_path.resolve() / "project"
        (project / "sub").mkdir(parents=True)
        script = tmp_path.resolve() / "tool.py"
        script.write_text(SCRIPT, encoding="utf-8")
        python = shlex.quote(Path(sys.executable).as_posix())
        tool = shlex.quote(script.as_posix())
        commands = {
            name: {"command": f"{python} {tool} {name} {self.CODES[name]}", "working-folder": folder}
            for name, folder in self.FOLDERS.items()
        }
        path = write_config(project, languages=["generic"])
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        data["languages"] = [{"id": "generic", "commands": commands}]
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        return project

    def _commands(self, project: Path) -> Dict[str, Tuple[FixedCommandFactory, str]]:
        config = HarnessConfigFile().load(project / "harness.yaml")
        pack = PackSet().packs(config)[0]
        return {
            command.name: (
                FixedCommandFactory(command.arguments, project / command.working_folder),
                command.working_folder,
            )
            for command in pack.commands("default")
        }

    def test_the_five_commands_are_the_ones_of_the_entry_in_order(self, tmp_path: Path) -> None:
        commands = self._commands(self._project(tmp_path))
        assert list(commands) == ["install", "format", "lint", "typecheck", "test"]
        assert {name: folder for name, (_, folder) in commands.items()} == self.FOLDERS

    @pytest.mark.parametrize("name", ["install", "format", "lint", "typecheck", "test"])
    def test_each_command_runs_in_its_working_folder_and_gives_its_exit_code(self, tmp_path: Path, name: str) -> None:
        project = self._project(tmp_path)
        factory, folder = self._commands(project)[name]
        run = factory.create()
        asyncio.run(run.execute())
        assert run.result is not None
        assert run.result.exit_code == self.CODES[name]
        other = project / ("sub" if folder == "." else ".")
        assert (project / folder / f"{name}.ran").is_file()
        assert not (other / f"{name}.ran").exists()
        assert (
            Path((project / folder / f"{name}.ran").read_text(encoding="utf-8")).resolve()
            == (project / folder).resolve()
        )
