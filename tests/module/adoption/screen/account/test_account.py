from __future__ import annotations

# Standard library imports
import logging
from typing import ClassVar, Dict, Optional

# Third-party imports
import keyring.core
import pytest
from keyring.backend import KeyringBackend

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.model.core.config.interface.adopt.account.config import AccountConfig
from hscaffold.module.adoption.screen.account.account import ScreenAccounts
from hscaffold.module.adoption.screen.exception import SEScreenAccountRefusedError
from tests.core.credential.keyring.refusing_keyring import RefusingKeyring
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestScreenAccounts:
    VARIABLE: ClassVar[str] = "ACME_QA_ADMIN"
    FROM_VARIABLE: ClassVar[str] = "variable-secret-4f1c9a"
    FROM_KEYRING: ClassVar[str] = "keyring-secret-7b2e5d"

    @pytest.fixture
    def stored(self, monkeypatch: pytest.MonkeyPatch) -> StandInKeyring:
        backend = StandInKeyring()
        backend.entries[(CredentialStore.SERVICE, self.VARIABLE)] = self.FROM_KEYRING
        self._install(monkeypatch, backend)
        return backend

    def _install(self, monkeypatch: pytest.MonkeyPatch, backend: KeyringBackend) -> None:
        monkeypatch.setattr(keyring.core, "_keyring_backend", backend)

    def _account(self, name: str = "admin", kind: Optional[str] = "test") -> AccountConfig:
        data: Dict[str, Optional[str]] = {"name": name, "kind": kind, "credential-key": self.VARIABLE}
        return AccountConfig.model_validate(data)

    def _assert_no_secret(self, text: str) -> None:
        assert self.FROM_VARIABLE not in text
        assert self.FROM_KEYRING not in text

    def test_accounts_all_marked_test_pass_the_check(self) -> None:
        ScreenAccounts([self._account("admin"), self._account("member")], environment={}).check()

    def test_no_account_passes_the_check(self) -> None:
        ScreenAccounts([], environment={}).check()

    @pytest.mark.parametrize(("kind", "shown"), [(None, "none"), ("real", "real")])
    def test_an_account_not_marked_test_is_refused_by_name(
        self,
        kind: Optional[str],
        shown: str,
        stored: StandInKeyring,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        caplog.set_level(logging.DEBUG)
        accounts = ScreenAccounts([self._account("zed-owner", kind)], environment={self.VARIABLE: self.FROM_VARIABLE})
        with pytest.raises(SEScreenAccountRefusedError) as refusal:
            accounts.check()
        assert "zed-owner" in refusal.value.message
        assert shown in refusal.value.message
        self._assert_no_secret(refusal.value.message)
        self._assert_no_secret(caplog.text)

    def test_the_first_refused_account_in_the_order_given_is_named(self) -> None:
        accounts = ScreenAccounts(
            [self._account("admin"), self._account("zed-first", None), self._account("abe-second", "real")],
            environment={},
        )
        with pytest.raises(SEScreenAccountRefusedError) as refusal:
            accounts.check()
        assert "zed-first" in refusal.value.message
        assert "abe-second" not in refusal.value.message

    def test_the_secret_is_the_variable_named_by_the_credential_key(
        self, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        backend = RefusingKeyring()
        self._install(monkeypatch, backend)
        account = self._account()
        accounts = ScreenAccounts([account], environment={self.VARIABLE: self.FROM_VARIABLE})
        assert accounts.secret(account) == self.FROM_VARIABLE
        assert backend.calls == []
        self._assert_no_secret(caplog.text)

    def test_the_variables_of_the_process_are_read_by_default(
        self, monkeypatch: pytest.MonkeyPatch, stored: StandInKeyring
    ) -> None:
        monkeypatch.setenv(self.VARIABLE, self.FROM_VARIABLE)
        account = self._account()
        assert ScreenAccounts([account]).secret(account) == self.FROM_VARIABLE

    @pytest.mark.parametrize("environment", [{}, {VARIABLE: ""}])
    def test_an_empty_or_missing_variable_falls_back_to_the_keyring(
        self, environment: Dict[str, str], stored: StandInKeyring, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        account = self._account()
        assert ScreenAccounts([account], environment=environment).secret(account) == self.FROM_KEYRING
        self._assert_no_secret(caplog.text)

    @pytest.mark.parametrize("environment", [{}, {VARIABLE: ""}])
    def test_a_secret_found_nowhere_is_none(self, environment: Dict[str, str], monkeypatch: pytest.MonkeyPatch) -> None:
        self._install(monkeypatch, StandInKeyring())
        account = self._account()
        assert ScreenAccounts([account], environment=environment).secret(account) is None

    def test_a_failing_keyring_gives_none_and_a_warning_naming_the_account(
        self, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        self._install(monkeypatch, StandInKeyring(failing=True))
        account = self._account("zed-owner")
        assert ScreenAccounts([account], environment={}).secret(account) is None
        warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
        assert len(warnings) == 1
        assert "zed-owner" in warnings[0]
        assert "KeyringError" in warnings[0]
        assert "told to fail" not in caplog.text
