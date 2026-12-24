from __future__ import annotations

import shutil
import subprocess
import tomllib
from pathlib import Path
from typing import ClassVar

import pytest

from tests.e2e.benchmark.install.install import EngineInstall


@pytest.mark.skipif(shutil.which("uv") is None, reason="uv is not on the PATH.")
@pytest.mark.timeout(3 * EngineInstall.TIMEOUT_S)
class TestEngineInstall:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]

    @pytest.fixture(scope="class")
    @staticmethod
    def work(tmp_path_factory: pytest.TempPathFactory) -> Path:
        return tmp_path_factory.mktemp("engine") / "work"

    @pytest.fixture(scope="class")
    @staticmethod
    def engine(work: Path) -> EngineInstall:
        return EngineInstall(TestEngineInstall.ROOT, work)

    @pytest.fixture(scope="class")
    @staticmethod
    def wheel(engine: EngineInstall) -> Path:
        return engine.build()

    @pytest.fixture(scope="class")
    @staticmethod
    def script(engine: EngineInstall, wheel: Path) -> Path:
        return engine.install(wheel)

    def test_building_the_engine_leaves_one_wheel_in_the_dist_folder(self, work: Path, wheel: Path) -> None:
        assert list((work / "dist").glob("harness_scaffold-*.whl")) == [wheel]

    def test_installing_the_wheel_gives_a_script_in_an_environment_of_its_own(self, work: Path, script: Path) -> None:
        assert script.is_file()
        assert script.is_relative_to(work / "venv")
        assert not script.is_relative_to(self.ROOT / ".venv")

    def test_the_installed_engine_reports_the_version_of_the_project(self, engine: EngineInstall, script: Path) -> None:
        project = tomllib.loads((self.ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]

        assert engine.version(script) == f"hscaffold {project['version']}"

    def test_the_installed_script_answers_help(self, script: Path) -> None:
        result = subprocess.run(
            [str(script), "--help"],
            capture_output=True,
            text=True,
            check=False,
            timeout=EngineInstall.TIMEOUT_S,
        )

        assert result.returncode == 0, result.stdout + result.stderr

    def test_a_root_without_a_pyproject_cannot_be_built(self, tmp_path: Path) -> None:
        root = tmp_path / "root"
        root.mkdir()
        engine = EngineInstall(root, tmp_path / "work")

        with pytest.raises(RuntimeError):
            engine.build()
