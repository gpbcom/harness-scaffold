"""The engine installed from its built wheel, so the head-to-head runs the package and not the source tree."""

from __future__ import annotations

# Standard library imports
import subprocess
import sys
from pathlib import Path
from typing import ClassVar, List


class EngineInstall:
    """The engine built into a wheel and installed into an environment of its own.

    Attributes:
        TIMEOUT_S (ClassVar[int]): The longest each process may run, in seconds.
        PYTHON (ClassVar[str]): The Python version of the environment.
        root (Path): The repository root, which holds ``pyproject.toml``.
        work (Path): The folder of the wheel and the environment.
    """

    TIMEOUT_S: ClassVar[int] = 600
    PYTHON: ClassVar[str] = "3.13"

    def __init__(self, root: Path, work: Path) -> None:
        """Keep the repository root and the work folder.

        Args:
            root (Path): The repository root, which holds ``pyproject.toml``.
            work (Path): A folder for the wheel and the environment, created when missing.
        """
        self.root = root.absolute()
        self.work = work.absolute()

    ############################
    # Internal Helpers Methods #
    ############################

    def _run(self, command: List[str], folder: Path) -> str:
        """Run one process and return what it wrote on its standard output.

        Args:
            command (List[str]): The program and its arguments.
            folder (Path): The folder the process runs in.

        Returns:
            str: The standard output of the process.

        Raises:
            RuntimeError: When the process exits non-zero.
        """
        result = subprocess.run(
            command,
            cwd=folder,
            capture_output=True,
            text=True,
            check=False,
            timeout=self.TIMEOUT_S,
        )
        if result.returncode != 0:
            raise RuntimeError(f"{command} exited with {result.returncode}.\n{result.stdout}{result.stderr}")
        return result.stdout

    ############################
    # Publicly Exposed Methods #
    ############################

    def build(self) -> Path:
        """Build the engine's wheel into the ``dist`` folder of the work folder.

        Returns:
            Path: The wheel built.

        Raises:
            RuntimeError: When ``uv`` fails, or when the folder does not hold exactly one wheel.
        """
        self.work.mkdir(parents=True, exist_ok=True)
        dist = self.work / "dist"
        self._run(["uv", "build", "--wheel", "--out-dir", str(dist)], self.root)
        wheels = sorted(dist.glob("harness_scaffold-*.whl"))
        if len(wheels) != 1:
            raise RuntimeError(f"Expected one wheel in {dist}, found {[wheel.name for wheel in wheels]}.")
        return wheels[0]

    def install(self, wheel: Path) -> Path:
        """Install the wheel into a new environment of the work folder.

        Args:
            wheel (Path): The wheel to install.

        Returns:
            Path: The console script of the environment.

        Raises:
            RuntimeError: When ``uv`` fails.
        """
        self.work.mkdir(parents=True, exist_ok=True)
        venv = self.work / "venv"
        binaries = venv / ("Scripts" if sys.platform == "win32" else "bin")
        suffix = ".exe" if sys.platform == "win32" else ""
        self._run(["uv", "venv", str(venv), "--python", self.PYTHON], self.work)
        python = binaries / f"python{suffix}"
        self._run(["uv", "pip", "install", "--python", str(python), str(wheel.absolute())], self.work)
        return binaries / f"hscaffold{suffix}"

    def version(self, script: Path) -> str:
        """Ask the installed engine for its version.

        Args:
            script (Path): The console script of the environment.

        Returns:
            str: The last non-empty line of ``--version``, stripped.

        Raises:
            RuntimeError: When the script exits non-zero, or writes nothing.
        """
        output = self._run([str(script), "--version"], self.work)
        lines = [line.strip() for line in output.splitlines() if line.strip()]
        if not lines:
            raise RuntimeError(f"{script} --version wrote no version.")
        return lines[-1]
