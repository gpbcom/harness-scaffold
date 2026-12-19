from __future__ import annotations

import shutil
import sys
import sysconfig
from pathlib import Path
from typing import Dict

import pytest

from tests.packaging.freeze.binary.helpers import (
    environment,
    executable,
    frozen_build,
    git_folder,
    run,
    tree,
    write_sample,
)


class TestFrozenInit:
    PLACEHOLDER = b"<PROGRAM>"

    def _console_script(self) -> Path:
        found = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
        if found is None:
            found = shutil.which("hscaffold", path=str(Path(sys.executable).parent))
        if found is None:
            pytest.skip("The console script hscaffold is not installed.")
        return Path(found)

    def _normalised(self, files: Dict[str, bytes], program: Path) -> Dict[str, bytes]:
        # A generated file may name the absolute path of the program that ran: both trees get a placeholder instead.
        names = {str(program).encode("utf-8"), program.as_posix().encode("utf-8")}
        result: Dict[str, bytes] = {}
        for name, content in files.items():
            for path in names:
                content = content.replace(path, self.PLACEHOLDER)
            result[name] = content
        return result

    def test_the_frozen_init_generates_what_the_package_generates(self, tmp_path: Path) -> None:
        build = frozen_build(tmp_path)
        git = git_folder(tmp_path)
        package_program = self._console_script()
        frozen_folder = tmp_path / "frozen" / "project"
        package_folder = tmp_path / "package" / "project"
        write_sample(frozen_folder)
        write_sample(package_folder)
        frozen_home = tmp_path / "frozen-home"
        package_home = tmp_path / "package-home"
        frozen_home.mkdir()
        package_home.mkdir()
        frozen_program = executable(build, "hscaffold")
        frozen = run(
            frozen_program,
            ["init", "--config", "harness.yaml"],
            frozen_folder,
            environment([build, git], frozen_home),
        )
        package = run(
            package_program,
            ["init", "--config", "harness.yaml"],
            package_folder,
            environment([git], package_home),
        )
        assert frozen.returncode == 0, frozen.stderr
        assert package.returncode == 0, package.stderr
        assert self._normalised(tree(frozen_folder), frozen_program) == self._normalised(
            tree(package_folder), package_program
        )

    def test_the_frozen_init_run_twice_leaves_the_same_tree(self, tmp_path: Path) -> None:
        build = frozen_build(tmp_path)
        git = git_folder(tmp_path)
        folder = tmp_path / "project"
        write_sample(folder)
        home = tmp_path / "home"
        home.mkdir()
        program = executable(build, "hscaffold")
        env = environment([build, git], home)
        first = run(program, ["init", "--config", "harness.yaml"], folder, env)
        after_first = tree(folder)
        second = run(program, ["init", "--config", "harness.yaml"], folder, env)
        assert first.returncode == 0, first.stderr
        assert second.returncode == 0, second.stderr
        assert tree(folder) == after_first
