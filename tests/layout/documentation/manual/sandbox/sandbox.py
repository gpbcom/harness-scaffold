from __future__ import annotations

# Standard library imports
import os
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path
from typing import ClassVar, Dict, Sequence, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.layout.documentation.manual.sandbox.outcome import SandboxOutcome


class ManualSandbox:
    """The sample project of the manual, in a folder of its own, with the installed ``hscaffold`` run on it.

    Attributes:
        PROJECT_NAME (str): The folder of the sample project.
        CLOSED_PROXY (str): A closed local port, so no run reaches the network.
        COLUMNS (str): The width of the output.
        TIMEOUT_S (int): The longest one run may take.
        COMMIT_DATE (str): The date of the sample's commit.
        IDENTITY (Tuple[str, str]): The name and address of the sample's commit.
        RULES (str): The sample's ``CLAUDE.md``.
        HARNESS (str): The sample's ``harness.yaml``, with no AI coding tool and a plain Git remote.
        DROPPED (Tuple[str, ...]): The caller's variables a run never sees.
        DROPPED_PREFIXES (Tuple[str, ...]): The starts of the caller's variables a run never sees.
        root (Path): The sample project.
        home (Path): The home folder of the runs.

    Notes:
        - **No AI coding tool is on the ``PATH`` of a run**, so the inference never starts a real agent.
        - **No run reaches the network**: the token is a stand-in and the proxy is a closed local port.
    """

    PROJECT_NAME: ClassVar[str] = "demo-project"
    CLOSED_PROXY: ClassVar[str] = "http://127.0.0.1:9"
    COLUMNS: ClassVar[str] = "100"
    TIMEOUT_S: ClassVar[int] = 240
    COMMIT_DATE: ClassVar[str] = "2026-01-01T00:00:00+00:00"
    IDENTITY: ClassVar[Tuple[str, str]] = ("Manual Tester", "manual@example.invalid")
    RULES: ClassVar[str] = (
        "# Project rules\n\n"
        "- Run the linter before every commit.\n"
        "- Name every test as a sentence.\n"
        "- Never log a secret.\n"
    )
    HARNESS: ClassVar[str] = (
        "project:\n  name: demo-project\n"
        "languages: []\n"
        "git:\n  host: plain\n"
        "project-management:\n  tool: none\n"
        "ai-tools: []\n"
    )
    DROPPED: ClassVar[Tuple[str, ...]] = (
        "NO_PROXY",
        "FORCE_COLOR",
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_INDEX_FILE",
        "GIT_COMMON_DIR",
        "GIT_OBJECT_DIRECTORY",
    )
    DROPPED_PREFIXES: ClassVar[Tuple[str, ...]] = ("HSCAFFOLD_", "XDG_")

    def __init__(self, base: Path) -> None:
        self.root = base / self.PROJECT_NAME
        self.home = base / "home"

    ############################
    # Internal Helpers Methods #
    ############################

    def _git(self) -> str:
        git = shutil.which("git")
        if git is None:
            pytest.skip("git is not on the PATH of this machine.")
        return git

    def _path_variable(self) -> str:
        folder = str(Path(self._git()).parent)
        registry = Registry()
        for name in registry.names(RegistryKind.AI_TOOL):
            executable = getattr(registry.get(RegistryKind.AI_TOOL, name)(), "executable", "")
            if executable and shutil.which(executable, path=folder):
                pytest.skip(f"The AI coding tool {executable} sits beside git, so it cannot be hidden.")
        return folder

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> ManualSandbox:
        """Write the sample project and its home folder, and commit the project once on ``main``."""
        git = self._git()
        files = {
            "CLAUDE.md": self.RULES,
            "harness.yaml": self.HARNESS,
            "pyproject.toml": (
                '[project]\nname = "demo-project"\nversion = "0.1.0"\nrequires-python = ">=3.13"\n\n'
                '[tool.ruff]\nline-length = 120\n\n[tool.ruff.lint]\nselect = ["E", "F", "I"]\n'
            ),
            "src/demo/__init__.py": "",
            "src/demo/greeting.py": 'def greet(name: str) -> str:\n    return f"Hello, {name}."\n',
        }
        self.home.mkdir(parents=True, exist_ok=True)
        for relative, text in files.items():
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
        environment = self.environment()
        for arguments in (
            ["init", "-b", "main"],
            ["add", "-A"],
            ["-c", "commit.gpgsign=false", "commit", "-m", "Sample project"],
        ):
            subprocess.run(
                [git, *arguments],
                cwd=self.root,
                env=environment,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
                timeout=self.TIMEOUT_S,
            )
        return self

    def environment(self) -> Dict[str, str]:
        """Return the variables of a run: the caller's, without what would change the output or reach the network."""
        environment = {
            key: value
            for key, value in os.environ.items()
            if key.upper() not in self.DROPPED and not key.upper().startswith(self.DROPPED_PREFIXES)
        }
        name, address = self.IDENTITY
        environment.update(
            {
                "PATH": self._path_variable(),
                "HOME": str(self.home),
                "USERPROFILE": str(self.home),
                "NO_COLOR": "1",
                "COLUMNS": self.COLUMNS,
                "PYTHONIOENCODING": "utf-8",
                "PYTHON_KEYRING_BACKEND": "keyring.backends.null.Keyring",
                "HSCAFFOLD_GITHUB_TOKEN": "not-a-token",
                "HTTPS_PROXY": self.CLOSED_PROXY,
                "https_proxy": self.CLOSED_PROXY,
                "GIT_AUTHOR_NAME": name,
                "GIT_AUTHOR_EMAIL": address,
                "GIT_COMMITTER_NAME": name,
                "GIT_COMMITTER_EMAIL": address,
                "GIT_AUTHOR_DATE": self.COMMIT_DATE,
                "GIT_COMMITTER_DATE": self.COMMIT_DATE,
            }
        )
        return environment

    def script(self) -> str:
        """Return the path of the installed ``hscaffold`` console script."""
        found = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
        found = found or shutil.which("hscaffold", path=str(Path(sys.executable).parent))
        if found is None:
            pytest.skip("The console script hscaffold is not installed.")
        return found

    def run(self, arguments: Sequence[str]) -> SandboxOutcome:
        """Run ``hscaffold`` in the sample, with no terminal."""
        result = subprocess.run(
            [self.script(), *arguments],
            cwd=self.root,
            env=self.environment(),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
            timeout=self.TIMEOUT_S,
        )
        return SandboxOutcome(result.returncode, result.stdout, result.stderr)
