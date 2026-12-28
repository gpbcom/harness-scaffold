from __future__ import annotations

# Standard library imports
import asyncio
import os
import subprocess
import sys
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.skill.catalog.catalog import HarnessCommandCatalogFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.core.file.template.template import Template
from hscaffold.module.ticket.start.rule.done.done import DoneTickets


class TestConventionParity:
    def _generate(self, project: Path) -> None:
        pack = PythonPack()
        config = HarnessConfigFile().load(project / "harness.yaml")
        for file in pack.skeleton(config, ["."]):
            target = project / file.target_path
            target.parent.mkdir(parents=True, exist_ok=True)
            template = Template(id=file.template, version="1", path=pack.template_path(file.template))
            TemplateRenderer([template]).write(file.template, config, target)

    def _conventions(self, project: Path) -> subprocess.CompletedProcess[str]:
        environment = {
            name: value for name, value in os.environ.items() if name != "PYTHONPATH" and not name.startswith("PYTEST_")
        }
        return subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/convention/test_conventions.py"],
            cwd=project,
            env=environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=300,
        )

    def test_the_code_rules_written_into_a_project_refuse_the_file_that_breaks_one(
        self, project: Path, write: Callable[[Path, str, str], Path]
    ) -> None:
        """Proves the parity row of ``TKT-33``."""
        self._generate(project)

        clean = self._conventions(project)
        write(
            project,
            "src/demo/pair.py",
            "from __future__ import annotations\n\n\n"
            'class First:\n    """A first class."""\n\n\n'
            'class Second:\n    """A second class."""\n',
        )
        broken = self._conventions(project)

        assert clean.returncode == 0, clean.stdout
        assert broken.returncode == 1, broken.stdout
        assert "pair.py" in broken.stdout
        assert "one-class-per-file" in broken.stdout
        assert "one-class-per-file" in [rule.name for rule in PythonPack().rules()]

    def test_done_tickets_are_read_in_a_shallow_clone_with_no_local_development_branch(
        self, tmp_path: Path, write: Callable[[Path, str, str], Path], git: Callable[..., str]
    ) -> None:
        """Proves the parity row of ``TKT-24``."""
        origin = tmp_path / "origin"
        origin.mkdir()
        git(origin, "init", "-q", "-b", "develop")
        write(origin, "one.txt", "one\n")
        git(origin, "add", "-A")
        git(origin, "commit", "-q", "-m", "T1.01: a merged ticket")
        git(origin, "branch", "feature/work")
        clone = tmp_path / "clone"
        git(
            tmp_path,
            "clone",
            "-q",
            "--depth",
            "1",
            "--no-single-branch",
            "-b",
            "feature/work",
            origin.as_uri(),
            str(clone),
        )

        done = asyncio.run(DoneTickets(clone, "develop").done())

        assert git(clone, "rev-parse", "--is-shallow-repository") == "true"
        assert git(clone, "branch", "--list", "develop") == ""
        assert done == {"T1.01"}

    def test_done_tickets_are_nothing_known_without_any_development_branch(
        self, project: Path, git: Callable[..., str]
    ) -> None:
        """Proves the parity row of ``TKT-24``."""
        git(project, "init", "-q", "-b", "feature/work")
        git(project, "add", "-A")
        git(project, "commit", "-q", "-m", "T1.01: not on develop")

        assert asyncio.run(DoneTickets(project, "develop").done()) == set()

    @pytest.mark.xfail(strict=True, reason="The engine lacks a layout rewrite of ticket documents.")
    def test_the_engine_has_a_command_that_rewrites_the_documents_of_moved_paths(self) -> None:
        """Proves the parity row of ``.claude/scripts/layout/rewrite_ticket_documents.py``."""
        names = [command.name for command in HarnessCommandCatalogFile().read().commands]

        assert [name for name in names if "rewrite" in name or "layout" in name]
