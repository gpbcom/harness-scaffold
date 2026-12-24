from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sysconfig
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from tests.extension.registry.throw_away_package import ThrowAwayPackage


class SampleProject:
    """Builds sample projects, real Git repositories, and runs the installed console script on them."""

    PYTHON_REMOTE = "https://github.com/acme/acme-api.git"
    TYPESCRIPT_REMOTE = "https://github.com/acme/acme-web.git"
    CI_FILE = ".github/workflows/ci.yml"
    PACK_GROUP = "hscaffold.language_packs"
    PACK_SOURCE = """
from pathlib import Path

from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.extension.pack.description.description import PackDescription
from hscaffold.model.extension.pack.recognition.recognition import PackRecognition


class Pack(LanguagePack):
    def describe(self):
        return PackDescription(id="@ID@", name="@NAME@", extensions=[".cob"], interface_version="1")

    def recognise(self, folder):
        @RECOGNISE@

    def skeleton(self, config, folders):
        return []

    def commands(self, toolchain):
        return []

    def checks(self, changed_paths):
        return []

    def hook_commands(self, path):
        return []

    def ci_steps(self, config):
        return []

    def config_files(self):
        return []

    def read_settings(self, file):
        return []

    def rules(self):
        return []

    def agent_instructions(self, kind):
        return []

    def scan(self, path, source):
        return []
"""

    ############################
    # Internal Helpers Methods #
    ############################

    def _git(self, folder: Path, arguments: List[str]) -> None:
        """Run one Git command in the folder."""
        subprocess.run(["git", *arguments], cwd=folder, check=True, capture_output=True)

    def _repository(self, folder: Path, files: Dict[str, str], remote: Optional[str]) -> Path:
        """Write the files into the folder, then make it a Git repository with one commit and a remote."""
        folder.mkdir(parents=True, exist_ok=True)
        for name, text in files.items():
            target = folder / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8", newline="\n")
        for arguments in (
            ["init", "-q"],
            ["config", "user.name", "Sample Author"],
            ["config", "user.email", "sample@example.com"],
            ["config", "core.autocrlf", "false"],
            ["add", "-A"],
            ["commit", "-q", "-m", "Initial commit"],
        ):
            self._git(folder, arguments)
        if remote is not None:
            self._git(folder, ["remote", "add", "origin", remote])
        return folder.resolve()

    def _search_path(self, home: Path) -> str:
        """Give a ``PATH`` that holds Git and no AI coding tool, whatever the machine has installed."""
        git = shutil.which("git")
        assert git is not None, "Git is not installed."
        if os.name == "nt":
            return str(Path(git).parent)
        tools = home / "tools"
        tools.mkdir(parents=True, exist_ok=True)
        link = tools / "git"
        if not link.exists():
            link.symlink_to(git)
        return str(tools)

    ############################
    # Publicly Exposed Methods #
    ############################

    def python(
        self,
        folder: Path,
        remote: Optional[str] = PYTHON_REMOTE,
        claude_text: str = "# Rules\n\nRun ruff before every commit.\n",
        ci_text: str = "name: ci\non: push\njobs: {}\n",
    ) -> Path:
        """Build a Python sample (uv) in the folder, as a Git repository with one commit."""
        files = {
            "pyproject.toml": '[project]\nname = "acme-api"\nversion = "0.1.0"\n\n[tool.uv]\ndev-dependencies = []\n',
            "uv.lock": "version = 1\n",
            "src/acme_api/__init__.py": "VERSION = '0.1.0'\n",
            "tests/test_api.py": "def test_api() -> None:\n    assert True\n",
            self.CI_FILE: ci_text,
            "CLAUDE.md": claude_text,
        }
        return self._repository(folder, files, remote)

    def typescript(self, folder: Path, remote: Optional[str] = TYPESCRIPT_REMOTE) -> Path:
        """Build a TypeScript sample (pnpm) in the folder, as a Git repository with one commit."""
        files = {
            "package.json": '{\n  "name": "acme-web",\n  "version": "0.1.0",\n  "private": true\n}\n',
            "pnpm-lock.yaml": "lockfileVersion: '9.0'\n",
            "tsconfig.json": '{\n  "compilerOptions": {\n    "strict": true\n  }\n}\n',
            "src/index.ts": "export const answer: number = 42;\n",
            self.CI_FILE: "name: ci\non: push\njobs: {}\n",
            "AGENTS.md": "# Agents\n\nRun the tests before every commit.\n",
        }
        return self._repository(folder, files, remote)

    def digest(self, folder: Path) -> str:
        """Hash the names and the bytes of every entry of the folder, ``.git`` included."""
        hasher = hashlib.sha256()
        for path in sorted(folder.rglob("*")):
            hasher.update(path.relative_to(folder).as_posix().encode("utf-8"))
            if path.is_file():
                hasher.update(path.read_bytes())
            else:
                hasher.update(b"/")
        return hasher.hexdigest()

    def names(self, folder: Path) -> List[str]:
        """List every entry of the folder, relative and sorted."""
        return [path.relative_to(folder).as_posix() for path in sorted(folder.rglob("*"))]

    def pack(self, site: Path, pack_id: str, name: str, manager: Optional[str], failing: bool = False) -> None:
        """Install a throw-away language pack named ``name`` that recognises every folder, or raises when it fails."""
        if failing:
            recognise = 'raise RuntimeError("the pack is broken")'
        else:
            recognise = f"return PackRecognition(folders=['.'], package_manager={manager!r})"
        source = self.PACK_SOURCE.replace("@ID@", pack_id).replace("@NAME@", name).replace("@RECOGNISE@", recognise)
        module = f"throwaway_{pack_id.replace('-', '_')}"
        package = ThrowAwayPackage(site, f"throwaway-{pack_id}").module(module, source)
        package.declare(self.PACK_GROUP, pack_id, f"{module}:Pack").install()

    def run(
        self,
        arguments: List[str],
        folder: Path,
        home: Path,
        site: Optional[Path] = None,
        level: Optional[str] = None,
    ) -> Tuple[int, str, str]:
        """Run the installed console script in the folder, with a state folder and a home of its own."""
        script = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
        assert script is not None, "The console script hscaffold is not installed."
        environment: Dict[str, str] = {
            **os.environ,
            "PATH": self._search_path(home),
            "NO_COLOR": "1",
            "COLUMNS": "120",
            "TERM": "dumb",
            "HOME": str(home),
            "USERPROFILE": str(home),
            "XDG_STATE_HOME": str(home / "state"),
        }
        if site is not None:
            environment["PYTHONPATH"] = os.pathsep.join([str(site), environment.get("PYTHONPATH", "")]).rstrip(
                os.pathsep
            )
        if level is not None:
            environment["HSCAFFOLD_LOG_LEVEL"] = level
        result = subprocess.run(
            [script, *arguments],
            cwd=folder,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=120,
            env=environment,
            check=False,
        )
        text = [data.decode("utf-8", errors="replace").replace("\r\n", "\n") for data in (result.stdout, result.stderr)]
        return result.returncode, text[0], text[1]

    def log_text(self, home: Path) -> str:
        """Read the log file the run wrote in the state folder of ``home``, an empty text when there is none."""
        log = home / "state" / "hscaffold" / "logs" / "hscaffold.log"
        return log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
