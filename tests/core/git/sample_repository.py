from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path


class SampleRepository:
    """A small Git repository with one commit, in a folder whose name holds spaces and accents."""

    def create(self, folder: Path) -> Path:
        repository = folder / "dossier é" / "sample répo"
        repository.mkdir(parents=True)
        for arguments in (
            ["init", "-q"],
            ["config", "user.name", "Sample Author"],
            ["config", "user.email", "sample@example.com"],
            ["config", "core.autocrlf", "false"],
        ):
            subprocess.run(["git", *arguments], cwd=repository, check=True, capture_output=True)
        files = {
            "README.md": "# Sample\n",
            "src/app.py": "print('app')\n",
            "tests/test_app.py": "def test_app() -> None:\n    assert True\n",
        }
        for name, text in files.items():
            target = repository / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=repository, check=True, capture_output=True)
        subprocess.run(["git", "commit", "-q", "-m", "Initial commit"], cwd=repository, check=True, capture_output=True)
        return repository.resolve()
