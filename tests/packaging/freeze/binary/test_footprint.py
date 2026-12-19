from __future__ import annotations

from pathlib import Path
from typing import List

from tests.packaging.freeze.binary.helpers import (
    environment,
    executable,
    frozen_build,
    git_folder,
    run,
    tree,
    write_sample,
)


class TestFrozenFootprint:
    def _entries(self, folder: Path) -> List[str]:
        return sorted(entry.name for entry in folder.iterdir())

    def test_the_frozen_binary_writes_only_in_its_work_folder_and_home(self, tmp_path: Path) -> None:
        build = frozen_build(tmp_path)
        git = git_folder(tmp_path)
        home = tmp_path / "home"
        work = tmp_path / "work"
        home.mkdir()
        work.mkdir()
        write_sample(work)
        build_before = tree(build)
        git_before = tree(git)
        entries_before = self._entries(tmp_path)
        program = executable(build, "hscaffold")
        env = environment([build, git], home)
        version = run(program, ["--version"], work, env)
        init = run(program, ["init", "--config", "harness.yaml"], work, env)
        assert version.returncode == 0, version.stderr
        assert init.returncode == 0, init.stderr
        assert tree(build) == build_before
        assert tree(git) == git_before
        assert self._entries(tmp_path) == entries_before
