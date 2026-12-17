from __future__ import annotations

# Standard library imports
import socket
import subprocess
from pathlib import Path
from typing import Callable, Dict, Optional, Tuple, Union

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller


@pytest.fixture
def plain_config() -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["fake"],
        "git": {"host": "plain"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


@pytest.fixture
def plain_git_config(plain_config: HarnessConfig) -> GitConfig:
    return plain_config.git


@pytest.fixture
def git() -> Callable[..., str]:
    def run(cwd: Path, *arguments: str) -> str:
        identity = [
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.com",
            "-c",
            "init.defaultBranch=main",
            "-c",
            "commit.gpgsign=false",
            "-c",
            "protocol.file.allow=always",
        ]
        done = subprocess.run(
            ["git", *identity, *arguments],
            cwd=cwd,
            capture_output=True,
            encoding="utf-8",
            check=True,
        )
        return done.stdout.strip()

    return run


@pytest.fixture
def commit(git: Callable[..., str]) -> Callable[[Path, str], str]:
    def make(root: Path, message: str) -> str:
        git(root, "commit", "--allow-empty", "-m", message)
        return git(root, "rev-parse", "HEAD")

    return make


@pytest.fixture
def bare(tmp_path: Path, git: Callable[..., str]) -> Path:
    path = tmp_path / "remote.git"
    path.mkdir()
    git(path, "init", "--bare")
    return path


@pytest.fixture
def clone(tmp_path: Path, bare: Path, git: Callable[..., str], commit: Callable[[Path, str], str]) -> Path:
    path = tmp_path / "clone"
    git(tmp_path, "clone", str(bare), str(path))
    commit(path, "first commit on main")
    git(path, "push", "--set-upstream", "origin", "main")
    git(path, "switch", "--create", "develop")
    commit(path, "first commit on develop")
    git(path, "push", "--set-upstream", "origin", "develop")
    return path


@pytest.fixture
def lonely(tmp_path: Path, git: Callable[..., str], commit: Callable[[Path, str], str]) -> Path:
    path = tmp_path / "lonely"
    path.mkdir()
    git(path, "init")
    commit(path, "first commit on main")
    return path


@pytest.fixture
def offline(monkeypatch: pytest.MonkeyPatch) -> None:
    loopback = ("127.0.0.1", "::1")
    original_connect = socket.socket.connect
    original_connect_ex = socket.socket.connect_ex
    original_create_connection = socket.create_connection

    def check(address: Union[Tuple[str, int], str]) -> None:
        if isinstance(address, tuple) and address and address[0] in loopback:
            return
        raise AssertionError("The adapter opened a network connection.")

    def connect(self: socket.socket, address: Tuple[str, int]) -> None:
        check(address)
        original_connect(self, address)

    def connect_ex(self: socket.socket, address: Tuple[str, int]) -> int:
        check(address)
        return original_connect_ex(self, address)

    def create_connection(address: Tuple[str, int], timeout: Optional[float] = None) -> socket.socket:
        check(address)
        return original_create_connection(address, timeout)

    monkeypatch.setattr(socket.socket, "connect", connect)
    monkeypatch.setattr(socket.socket, "connect_ex", connect_ex)
    monkeypatch.setattr(socket, "create_connection", create_connection)


@pytest.fixture
def make_adapter(plain_git_config: GitConfig) -> Callable[..., PlainGitAdapter]:
    def build(root: Path, caller: GitCaller = GitCaller.PERSON) -> PlainGitAdapter:
        return PlainGitAdapter(plain_git_config, caller, root=root)

    return build
