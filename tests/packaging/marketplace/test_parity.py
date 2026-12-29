from __future__ import annotations

import hashlib
import importlib.util
import os
import shutil
import subprocess
from pathlib import Path
from typing import ClassVar, Dict, List

import pytest
from pydantic import JsonValue

from tests.contract.ai.skill.run.stand_in_hscaffold import StandInHscaffold


class TestParity:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[3]
    SCRIPT: ClassVar[Path] = ROOT / "packaging" / "marketplaces" / "plugin.py"
    VERSION: ClassVar[str] = "1.2.3"
    ANSWERS: ClassVar[str] = "<answers>"
    PROJECTS: ClassVar[Dict[str, Dict[str, str]]] = {
        "new": {"README.md": "# Sample\n"},
        "existing": {
            "README.md": "# Sample\n",
            "pyproject.toml": '[project]\nname = "sample"\nversion = "0.1.0"\n',
            "src/sample/app.py": "print('sample')\n",
        },
    }

    def _setup_lines(self, tmp_path: Path) -> List[str]:
        """Return the lines of the setup skill that run ``hscaffold``, built from the real templates."""
        spec = importlib.util.spec_from_file_location("marketplace_plugin", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        wheel = f"harness_scaffold-{self.VERSION}-py3-none-any.whl"
        checksums = tmp_path / "SHA256SUMS"
        checksums.write_text(f"{hashlib.sha256(b'wheel').hexdigest()}  {wheel}\n", encoding="utf-8")
        skills = module.MarketplacePlugin(self.VERSION, checksums).skills()
        texts = {skill.name: skill.text for skill in skills}
        assert "hscaffold-setup" in texts
        return [line.strip() for line in texts["hscaffold-setup"].splitlines() if line.strip().startswith("hscaffold ")]

    def _project(self, tmp_path: Path, kind: str) -> Path:
        """Write a sample project, new (no source file) or existing."""
        folder = tmp_path / "project"
        for name, text in self.PROJECTS[kind].items():
            path = folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return folder

    def _files(self, folder: Path) -> Dict[str, bytes]:
        """Return every file below a folder, by relative path."""
        return {path.relative_to(folder).as_posix(): path.read_bytes() for path in folder.rglob("*") if path.is_file()}

    def _run(self, stand_in: StandInHscaffold, command: List[str], project: Path) -> Dict[str, JsonValue]:
        """Run a command in the project against the stand-in, and return what the stand-in recorded."""
        stand_in.record_path.unlink(missing_ok=True)
        search_path = os.pathsep.join([str(stand_in.folder), os.environ.get("PATH", "")])
        executable = shutil.which(command[0], path=search_path)
        assert executable is not None
        subprocess.run([executable, *command[1:]], cwd=project, env={**os.environ, "PATH": search_path}, check=True)
        return stand_in.record()

    @pytest.mark.parametrize("kind", PROJECTS)
    @pytest.mark.parametrize(
        ("line", "terminal"),
        [
            ("hscaffold init --config <answers>", ["hscaffold", "init", "--config", ANSWERS]),
            ("hscaffold adopt", ["hscaffold", "adopt"]),
        ],
        ids=["init", "adopt"],
    )
    def test_a_writing_line_of_the_setup_skill_runs_what_the_terminal_runs(
        self, line: str, terminal: List[str], kind: str, tmp_path: Path
    ) -> None:
        assert line in self._setup_lines(tmp_path)
        project = self._project(tmp_path, kind)
        answers = tmp_path / "answer" / "harness.yaml"
        answers.parent.mkdir()
        answers.write_text("project:\n  name: sample\n", encoding="utf-8")
        before = self._files(project)
        stand_in = StandInHscaffold(tmp_path / "bin")
        stand_in.install(0)
        skill_command = [str(answers) if word == self.ANSWERS else word for word in line.split()]
        terminal_command = [str(answers) if word == self.ANSWERS else word for word in terminal]

        by_skill = self._run(stand_in, skill_command, project)
        by_terminal = self._run(stand_in, terminal_command, project)

        assert by_skill == by_terminal
        assert by_skill["arguments"] == terminal_command[1:]
        assert Path(str(by_skill["folder"])).resolve() == project.resolve()
        assert not answers.resolve().is_relative_to(project.resolve())
        assert self._files(project) == before
