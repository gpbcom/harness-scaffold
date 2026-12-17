from __future__ import annotations

import logging
import secrets
from pathlib import Path
from typing import Iterator, List, Optional

import keyring
import pytest
from keyring.backend import KeyringBackend
from keyring.backends.fail import Keyring as NoKeyring
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.exception import SEException
from hscaffold.core.terminal.error.report import ErrorReport
from hscaffold.core.terminal.log.mask import SecretMask
from hscaffold.core.terminal.log.setup import LogSetup
from hscaffold.model.core.credential.token.token import CredentialToken
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestTokenLeaks:
    VARIABLE = CredentialToken.VARIABLE_PREFIX + "GITHUB" + CredentialToken.VARIABLE_SUFFIX

    @pytest.fixture
    def token(self) -> str:
        return "ghp_" + secrets.token_hex(20)

    @pytest.fixture
    def mask(self, capfd: pytest.CaptureFixture[str], caplog: pytest.LogCaptureFixture) -> Iterator[SecretMask]:
        target = logging.getLogger(LogSetup.LOGGER_NAME)
        previous_level = target.level
        mask = SecretMask()
        handler = LogSetup(environment={"HSCAFFOLD_LOG_LEVEL": "DEBUG"}, mask=mask).configure()
        caplog.set_level(logging.DEBUG, logger=LogSetup.LOGGER_NAME)
        yield mask
        target.removeHandler(handler)
        target.setLevel(previous_level)

    @pytest.fixture
    def installed(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
        monkeypatch.chdir(tmp_path)
        monkeypatch.delenv(self.VARIABLE, raising=False)
        previous = keyring.get_keyring()
        yield
        keyring.set_keyring(previous)

    def _install(self, backend: KeyringBackend) -> None:
        keyring.set_keyring(backend)

    def _run(self, mask: SecretMask, arguments: List[str], token_input: Optional[str] = None) -> Result:
        application = HscaffoldCommand().application()
        result = CliRunner().invoke(application, arguments, input=token_input)
        if isinstance(result.exception, SEException):
            ErrorReport(mask).write(result.exception)
        return result

    def _assert_no_leak(
        self,
        token: str,
        result: Result,
        capfd: pytest.CaptureFixture[str],
        caplog: pytest.LogCaptureFixture,
        tmp_path: Path,
    ) -> None:
        captured = capfd.readouterr()
        assert token not in captured.out
        assert token not in captured.err
        assert token not in result.output
        assert token not in result.stdout
        assert token not in str(result.exception or "")
        for record in caplog.records:
            assert token not in record.getMessage()
            assert token not in (record.exc_text or "")
        assert token not in caplog.text
        for path in tmp_path.rglob("*"):
            if path.is_file():
                assert token.encode() not in path.read_bytes()

    def test_set_show_and_remove_leak_no_token_at_debug(
        self,
        token: str,
        mask: SecretMask,
        installed: None,
        capfd: pytest.CaptureFixture[str],
        caplog: pytest.LogCaptureFixture,
        tmp_path: Path,
    ) -> None:
        backend = StandInKeyring()
        self._install(backend)
        for arguments, token_input in (
            (["credentials", "set", "github"], token + "\n"),
            (["credentials", "show", "github"], None),
            (["credentials", "remove", "github"], None),
        ):
            result = self._run(mask, arguments, token_input)
            assert result.exit_code == 0
            self._assert_no_leak(token, result, capfd, caplog, tmp_path)

    def test_the_token_of_the_variable_leaks_nowhere_at_debug(
        self,
        token: str,
        mask: SecretMask,
        installed: None,
        monkeypatch: pytest.MonkeyPatch,
        capfd: pytest.CaptureFixture[str],
        caplog: pytest.LogCaptureFixture,
        tmp_path: Path,
    ) -> None:
        self._install(StandInKeyring())
        monkeypatch.setenv(self.VARIABLE, token)
        result = self._run(mask, ["credentials", "show", "github"])
        assert result.exit_code == 0
        self._assert_no_leak(token, result, capfd, caplog, tmp_path)

    def test_a_failing_set_leaks_no_token(
        self,
        token: str,
        mask: SecretMask,
        installed: None,
        capfd: pytest.CaptureFixture[str],
        caplog: pytest.LogCaptureFixture,
        tmp_path: Path,
    ) -> None:
        self._install(StandInKeyring(failing=True))
        result = self._run(mask, ["credentials", "set", "github"], token + "\n")
        assert result.exit_code != 0
        self._assert_no_leak(token, result, capfd, caplog, tmp_path)

    def test_a_failing_show_with_an_empty_variable_leaks_no_token(
        self,
        token: str,
        mask: SecretMask,
        installed: None,
        monkeypatch: pytest.MonkeyPatch,
        capfd: pytest.CaptureFixture[str],
        caplog: pytest.LogCaptureFixture,
        tmp_path: Path,
    ) -> None:
        self._install(StandInKeyring(failing=True))
        monkeypatch.setenv(self.VARIABLE, "")
        result = self._run(mask, ["credentials", "show", "github"])
        assert result.exit_code != 0
        self._assert_no_leak(token, result, capfd, caplog, tmp_path)

    def test_a_machine_with_no_keyring_leaks_no_token(
        self,
        token: str,
        mask: SecretMask,
        installed: None,
        capfd: pytest.CaptureFixture[str],
        caplog: pytest.LogCaptureFixture,
        tmp_path: Path,
    ) -> None:
        self._install(NoKeyring())
        mask.register(token)
        result = self._run(mask, ["credentials", "show", "github"])
        assert result.exit_code != 0
        self._assert_no_leak(token, result, capfd, caplog, tmp_path)
