from __future__ import annotations

# Standard library imports
import os
import shutil
import subprocess
from pathlib import Path
from typing import Callable, Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
import hscaffold
from hscaffold.core.skill.catalog.catalog import HarnessCommandCatalogFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from tests.contract.ai.skill.run.stand_in_hscaffold import StandInHscaffold


@pytest.fixture
def catalogue() -> Dict[str, Tuple[List[str], bool]]:
    commands = HarnessCommandCatalogFile().read().person_commands()
    return {command.name: (command.words, command.confirms) for command in commands}


@pytest.fixture
def rendered_skill(harness_config: HarnessConfig) -> Callable[[str], str]:
    folder = Path(hscaffold.__file__).resolve().parent / "conf" / "templates" / "adapter" / "ai" / "command"

    def render(name: str) -> str:
        template = Template(id=name, version="1", path=folder / f"{name}.md")
        return TemplateRenderer([template]).render(name, harness_config).text

    return render


@pytest.fixture
def stand_in(tmp_path: Path) -> StandInHscaffold:
    return StandInHscaffold(tmp_path / "bin")


@pytest.fixture
def search_path(stand_in: StandInHscaffold) -> str:
    return os.pathsep.join([str(stand_in.folder), os.environ.get("PATH", "")])


@pytest.fixture
def run_line(search_path: str, project_folder: Path) -> Callable[[List[str]], subprocess.CompletedProcess[str]]:
    def run(line: List[str]) -> subprocess.CompletedProcess[str]:
        executable = shutil.which(line[0], path=search_path)
        assert executable is not None, f"{line[0]} is not on the search path"
        return subprocess.run(
            [executable, *line[1:]],
            cwd=project_folder,
            env={**os.environ, "PATH": search_path},
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    return run
