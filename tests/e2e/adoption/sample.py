from __future__ import annotations

# Standard library imports
import hashlib
import json
import os
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue, TypeAdapter

# First-party imports
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind


class AdoptionSample:
    """A sample project to adopt, in a folder of its own, with the installed ``hscaffold`` run on it.

    Notes:
        - **No AI coding tool is on the ``PATH`` of a run**, so the inference never starts a real agent.
        - **No run reaches the network**: the token is a stand-in and the proxy is a closed local port, so the doctor
          reports the Git host as not read, whichever host the installation chose.
    """

    BACKUPS: ClassVar[str] = ".hscaffold/adoption/backups"
    REPORT_JSON: ClassVar[str] = ".hscaffold/adoption/report.json"
    REPORT_MARKDOWN: ClassVar[str] = ".hscaffold/adoption/report.md"
    MANIFEST: ClassVar[str] = f"{ManifestFile.FOLDER_NAME}/{ManifestFile.FILE_NAME}"
    CLOSED_PROXY: ClassVar[str] = "http://127.0.0.1:9"
    RULES: ClassVar[str] = (
        "# Project rules\n\n"
        "- Run the linter before every commit.\n"
        "- Name every test as a sentence.\n"
        "- Never log a secret.\n"
    )

    def __init__(self, base: Path) -> None:
        self.root = base / "demo-project"
        self.home = base / "home"

    ############################
    # Internal Helpers Methods #
    ############################

    def _write(self, files: Dict[str, str]) -> None:
        self.home.mkdir(parents=True, exist_ok=True)
        for relative, text in files.items():
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")

    def _script(self) -> str:
        found = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
        found = found or shutil.which("hscaffold", path=str(Path(sys.executable).parent))
        if found is None:
            pytest.skip("The console script hscaffold is not installed.")
        return found

    def _path_variable(self) -> str:
        git = shutil.which("git")
        if git is None:
            pytest.skip("git is not on the PATH of this machine.")
        folder = str(Path(git).parent)
        registry = Registry()
        for name in registry.names(RegistryKind.AI_TOOL):
            executable = getattr(registry.get(RegistryKind.AI_TOOL, name)(), "executable", "")
            if executable and shutil.which(executable, path=folder):
                pytest.skip(f"The AI coding tool {executable} sits beside git, so it cannot be hidden.")
        return folder

    def _environment(self) -> Dict[str, str]:
        dropped = ("NO_PROXY", "FORCE_COLOR")
        environment = {
            key: value
            for key, value in os.environ.items()
            if not key.upper().startswith("HSCAFFOLD_") and key.upper() not in dropped
        }
        environment.update(
            {
                "PATH": self._path_variable(),
                "HOME": str(self.home),
                "USERPROFILE": str(self.home),
                "NO_COLOR": "1",
                "PYTHONIOENCODING": "utf-8",
                "PYTHON_KEYRING_BACKEND": "keyring.backends.null.Keyring",
                "HSCAFFOLD_GITHUB_TOKEN": "not-a-token",
                "HTTPS_PROXY": self.CLOSED_PROXY,
                "https_proxy": self.CLOSED_PROXY,
            }
        )
        return environment

    ############################
    # Publicly Exposed Methods #
    ############################

    def python(self) -> AdoptionSample:
        self._write(
            {
                "CLAUDE.md": self.RULES,
                "pyproject.toml": (
                    '[project]\nname = "demo-project"\nversion = "0.1.0"\nrequires-python = ">=3.13"\n\n'
                    '[tool.ruff]\nline-length = 120\n\n[tool.ruff.lint]\nselect = ["E", "F", "I"]\n'
                ),
                "src/demo/__init__.py": "",
                "src/demo/greeting.py": 'def greet(name: str) -> str:\n    return f"Hello, {name}."\n',
            }
        )
        return self

    def typescript(self) -> AdoptionSample:
        package: JsonValue = {
            "name": "demo-project",
            "version": "0.1.0",
            "private": True,
            "scripts": {"lint": "eslint src", "typecheck": "tsc --noEmit"},
            "devDependencies": {"eslint": "^8.57.0", "typescript": "^5.4.0"},
        }
        compiler: JsonValue = {"compilerOptions": {"strict": True, "target": "ES2022"}, "include": ["src"]}
        linter: JsonValue = {"root": True, "rules": {"eqeqeq": "error", "no-console": "error"}}
        self._write(
            {
                "CLAUDE.md": self.RULES,
                "package.json": json.dumps(package, indent=2) + "\n",
                "tsconfig.json": json.dumps(compiler, indent=2) + "\n",
                ".eslintrc.json": json.dumps(linter, indent=2) + "\n",
                "src/greeting.ts": "export const greet = (name: string): string => `Hello, ${name}.`;\n",
            }
        )
        return self

    def run(self, *arguments: str) -> Tuple[int, str]:
        """Run ``hscaffold`` in the sample, with no terminal.

        Returns:
            Tuple[int, str]: The exit code, and both outputs with every run of blanks made one space.
        """
        result = subprocess.run(
            [self._script(), *arguments],
            cwd=self.root,
            env=self._environment(),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
            timeout=240,
        )
        return result.returncode, " ".join(f"{result.stdout}\n{result.stderr}".split())

    def files(self) -> Dict[str, bytes]:
        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted(self.root.rglob("*"))
            if path.is_file()
        }

    def hashes(self) -> Dict[str, str]:
        return {name: hashlib.sha256(content).hexdigest() for name, content in self.files().items()}

    def backup_runs(self) -> List[str]:
        folder = self.root / self.BACKUPS
        return sorted(path.name for path in folder.iterdir()) if folder.is_dir() else []

    def report(self) -> Dict[str, JsonValue]:
        return json.loads((self.root / self.REPORT_JSON).read_text(encoding="utf-8"))

    def backed_up(self) -> List[str]:
        entries = TypeAdapter(List[Dict[str, str]]).validate_python(self.report()["backups"])
        return sorted(entry["original"] for entry in entries)

    def installed(self) -> List[str]:
        return TypeAdapter(List[str]).validate_python(self.report()["installed"])

    def strings(self, value: JsonValue) -> List[str]:
        if isinstance(value, str):
            return [value]
        if isinstance(value, dict):
            return [text for pair in value.items() for item in pair for text in self.strings(item)]
        if isinstance(value, list):
            return [text for item in value for text in self.strings(item)]
        return []
