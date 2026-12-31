from __future__ import annotations

# Standard library imports
import socket
from pathlib import Path
from typing import Callable, Dict, List, Tuple, Union

# Third-party imports
import pytest
from typer.testing import Result


class TestNoSchedulerTouched:
    def contents(self, folder: Path) -> Dict[str, bytes]:
        return {path.relative_to(folder).as_posix(): path.read_bytes() for path in folder.rglob("*") if path.is_file()}

    @pytest.fixture
    def project(self, repository: Path) -> Path:
        path = repository / "harness.yaml"
        text = path.read_text(encoding="utf-8")
        chosen = text.replace("modules:\n", "  - {id: codex, scope: project}\nmodules:\n")
        path.write_text(f"{chosen}  board: true\n", encoding="utf-8")
        return repository

    @pytest.fixture
    def home(self, project: Path, tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch) -> Path:
        folder = tmp_path_factory.mktemp("home")
        (folder / ".codex").mkdir()
        (folder / ".codex" / "config.toml").write_text('model = "gpt-5-codex"\n', encoding="utf-8")
        monkeypatch.setenv("HOME", str(folder))
        monkeypatch.setenv("USERPROFILE", str(folder))
        monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
        monkeypatch.delenv("CODEX_HOME", raising=False)
        return folder

    @pytest.fixture
    def connections(self, monkeypatch: pytest.MonkeyPatch) -> List[Union[Tuple[str, int], str]]:
        """Refuse and record every connection.

        The one ``socket.socketpair`` makes to itself on Windows, for the event loop, is let through.
        """
        attempts: List[Union[Tuple[str, int], str]] = []
        pairing: List[bool] = []
        real_connect = socket.socket.connect
        real_pair = socket.socketpair

        def connect(sock: socket.socket, address: Union[Tuple[str, int], str]) -> None:
            if pairing:
                real_connect(sock, address)
                return
            attempts.append(address)
            raise OSError(f"No connection is allowed, asked for {address!r}.")

        def socketpair(*arguments: int) -> Tuple[socket.socket, socket.socket]:
            pairing.append(True)
            try:
                return real_pair(*arguments)
            finally:
                pairing.pop()

        monkeypatch.setattr(socket.socket, "connect", connect)
        monkeypatch.setattr(socket, "socketpair", socketpair)
        return attempts

    def test_no_command_writes_a_scheduler_file_or_opens_a_connection(
        self,
        home: Path,
        connections: List[Union[Tuple[str, int], str]],
        invoke: Callable[[List[str]], Result],
    ) -> None:
        codex = self.contents(home / ".codex")

        for arguments, code in (
            (["board", "schedule"], 0),
            (["board", "schedule", "--cloud"], 1),
            (["upgrade", "--yes"], 0),
        ):
            result = invoke(arguments)
            assert result.exit_code == code, f"{arguments}: {result.output}{result.exception!r}"

        assert self.contents(home / ".claude" / "scheduled-tasks") == {}
        assert self.contents(home / ".codex") == codex
        assert connections == []
