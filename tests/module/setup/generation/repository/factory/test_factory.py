from __future__ import annotations

import asyncio
import shutil
from pathlib import Path

import pytest

from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.setup.generation.repository.factory.factory import RepositoryInitFactory
from hscaffold.module.setup.generation.repository.init import RepositoryInit

needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="Git is not installed")


class TestRepositoryInitFactory:
    def test_it_is_a_runnable_factory(self, tmp_path: Path) -> None:
        assert isinstance(RepositoryInitFactory(tmp_path), RunnableFactory)

    def test_create_builds_a_new_runnable_for_the_folder_each_time(self, tmp_path: Path) -> None:
        factory = RepositoryInitFactory(tmp_path, "my-git")
        first = factory.create()
        second = factory.create()
        assert isinstance(first, RepositoryInit)
        assert first is not second
        assert (first.project_root, first.executable) == (tmp_path, "my-git")
        assert (first.reason, first.created, first.process) == (None, False, None)

    def test_git_is_the_default_executable(self, tmp_path: Path) -> None:
        assert RepositoryInitFactory(tmp_path).create().executable == "git"

    @needs_git
    def test_the_runnable_it_builds_initialises_the_folder(self, tmp_path: Path) -> None:
        repository = RepositoryInitFactory(tmp_path).create()
        asyncio.run(repository.execute())
        assert repository.created is True
        assert (tmp_path / ".git").is_dir()
