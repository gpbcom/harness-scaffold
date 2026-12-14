from __future__ import annotations

# Standard library imports
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest


class LocalSource:
    """A local Git repository that stands in for a pack source, driven through the real ``git`` and ``ssh-keygen``."""

    MANIFEST: str = "hscaffold-pack.yaml"
    TRUSTED: str = "trusted"
    UNTRUSTED: str = "untrusted"
    NAME: str = "Pack Author"
    EMAIL: str = "author@example.invalid"

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.keys = folder.parent.parent / "keys"
        self.manifest_text = ""
        self.files: Dict[str, str] = {}
        self.links: Dict[str, str] = {}
        self.started = False

    ############################
    # Internal Helpers Methods #
    ############################

    def _git(self, *arguments: str) -> str:
        command: List[str] = [
            "git",
            "-c",
            f"user.name={self.NAME}",
            "-c",
            f"user.email={self.EMAIL}",
            "-c",
            "commit.gpgsign=false",
            "-c",
            "tag.gpgsign=false",
            *arguments,
        ]
        done = subprocess.run(command, cwd=self.folder, check=True, capture_output=True, text=True, encoding="utf-8")
        return done.stdout

    def _write(self) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        if not self.started:
            self._git("init", "--quiet", "-b", "main")
            self.started = True
        if self.manifest_text:
            (self.folder / self.MANIFEST).write_bytes(self.manifest_text.encode("utf-8"))
        for path, text in self.files.items():
            target = self.folder / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(text.encode("utf-8"))
        for path, destination in self.links.items():
            link = self.folder / path
            link.parent.mkdir(parents=True, exist_ok=True)
            if not link.is_symlink():
                link.symlink_to(destination)

    ############################
    # Publicly Exposed Methods #
    ############################

    @staticmethod
    def make_keys(directory: Path) -> None:
        directory.mkdir(parents=True, exist_ok=True)
        for name in (LocalSource.TRUSTED, LocalSource.UNTRUSTED):
            subprocess.run(
                ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", name, "-f", str(directory / name)],
                check=True,
                capture_output=True,
            )

    @staticmethod
    def available() -> bool:
        return shutil.which("ssh-keygen") is not None

    @property
    def url(self) -> str:
        return self.folder.resolve().as_uri()

    @property
    def trusted_fingerprint(self) -> str:
        done = subprocess.run(
            ["ssh-keygen", "-l", "-f", str(self.keys / f"{self.TRUSTED}.pub")],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        return done.stdout.split()[1]

    def with_manifest(self, kind: str, name: str, engine: str) -> LocalSource:
        self.manifest_text = f"kind: {kind}\nname: {name}\nengine: '{engine}'\n"
        return self

    def with_file(self, path: str, text: str) -> LocalSource:
        self.files[path] = text
        return self

    def with_link(self, path: str, destination: str) -> LocalSource:
        self.links[path] = destination
        return self

    def tag(self, version: str, signing: str = "trusted") -> LocalSource:
        if signing != "none" and not self.available():
            pytest.skip("ssh-keygen is not installed")
        self._write()
        self._git("add", "--all")
        self._git("commit", "--quiet", "--allow-empty", "-m", f"Pack {version}")
        if signing == "none":
            self._git("tag", "-a", "-m", f"Pack {version}", version)
        else:
            key = self.keys / (self.TRUSTED if signing == "trusted" else self.UNTRUSTED)
            self._git(
                "-c", "gpg.format=ssh", "-c", f"user.signingkey={key}", "tag", "-s", "-m", f"Pack {version}", version
            )
        return self
