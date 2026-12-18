from __future__ import annotations

import socket
from pathlib import Path
from typing import Iterator, List, Tuple

import keyring
import pytest
import typer.main
from typer._click.core import Command

from hscaffold.command.hscaffold import HscaffoldCommand
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring
from tests.telemetry.collector.server import StandInCollector
from tests.telemetry.run.session import CommandSession


@pytest.fixture(autouse=True)
def quiet_keyring(monkeypatch: pytest.MonkeyPatch) -> StandInKeyring:
    """Give every test an empty in-memory keyring, so that no other test's keyring leaks into a run."""
    stand_in = StandInKeyring()
    monkeypatch.setattr(keyring, "get_keyring", lambda: stand_in)
    return stand_in


@pytest.fixture
def session(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> CommandSession:
    return CommandSession(tmp_path, monkeypatch)


@pytest.fixture
def collector() -> Iterator[StandInCollector]:
    stand_in = StandInCollector()
    stand_in.start()
    yield stand_in
    stand_in.close()


@pytest.fixture
def connections(monkeypatch: pytest.MonkeyPatch) -> List[Tuple[str, ...]]:
    """Record every network connection a socket is asked to open, and refuse it.

    A connection to a local Unix socket (the keyring's D-Bus) is no network call, so it passes through.
    """
    opened: List[Tuple[str, ...]] = []
    unix_family = getattr(socket, "AF_UNIX", None)
    real_connect = socket.socket.connect
    real_connect_ex = socket.socket.connect_ex

    def refuse(self: socket.socket, address: str) -> None:
        if unix_family is not None and self.family == unix_family:
            return real_connect(self, address)
        opened.append((str(address),))
        raise OSError("Connections are refused in this test.")

    def refuse_ex(self: socket.socket, address: str) -> int:
        if unix_family is not None and self.family == unix_family:
            return real_connect_ex(self, address)
        opened.append((str(address),))
        raise OSError("Connections are refused in this test.")

    monkeypatch.setattr("socket.socket.connect", refuse)
    monkeypatch.setattr("socket.socket.connect_ex", refuse_ex)
    return opened


@pytest.fixture
def command_paths() -> List[List[str]]:
    """Every command and group the application registers, as the words that call it."""
    root = typer.main.get_command(HscaffoldCommand().application())

    def walk(command: Command, prefix: List[str]) -> List[List[str]]:
        paths: List[List[str]] = []
        for name, child in (command.commands if hasattr(command, "commands") else {}).items():
            paths.append([*prefix, name])
            paths.extend(walk(child, [*prefix, name]))
        return paths

    return walk(root, [])
