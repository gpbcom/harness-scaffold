from __future__ import annotations

import logging

import pytest

from hscaffold.core.credential.exception import SECredentialKeyringError, SECredentialMissingError
from hscaffold.core.credential.store import CredentialStore
from hscaffold.core.terminal.log.mask import SecretMask
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestEntry:
    KEY = "notify-hook"
    VALUE = "https://hooks.example.test/in?token=9b1d4e77c2a0"

    def _store(self, backend: StandInKeyring, mask: SecretMask) -> CredentialStore:
        return CredentialStore(environment={}, backend=backend, masks=[mask])

    def _backend(self, value: str) -> StandInKeyring:
        backend = StandInKeyring()
        backend.entries[("hscaffold", self.KEY)] = value
        return backend

    def test_the_entry_of_the_hscaffold_service_named_by_the_key_is_read(self) -> None:
        backend = self._backend(self.VALUE)
        backend.entries[("hscaffold", "other-hook")] = "https://other.example.test/"
        backend.entries[("another-service", self.KEY)] = "https://elsewhere.example.test/"
        assert self._store(backend, SecretMask()).read_entry(self.KEY) == self.VALUE

    @pytest.mark.parametrize("stored", [f"  {VALUE}  ", f"\n{VALUE}\n", f"\t{VALUE} "])
    def test_the_value_is_read_stripped_and_masked(self, stored: str) -> None:
        mask = SecretMask()
        assert self._store(self._backend(stored), mask).read_entry(self.KEY) == self.VALUE
        assert mask.mask(f"posting to {self.VALUE}") == f"posting to {SecretMask.MASK}"

    def test_reading_logs_the_name_of_the_key_and_never_the_value(self, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        self._store(self._backend(self.VALUE), SecretMask()).read_entry(self.KEY)
        assert self.KEY in caplog.text
        assert self.VALUE not in caplog.text
        assert "9b1d4e77c2a0" not in caplog.text

    def test_an_absent_entry_is_a_missing_credential(self, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        with pytest.raises(SECredentialMissingError) as refusal:
            self._store(StandInKeyring(), SecretMask()).read_entry(self.KEY)
        assert self.KEY in str(refusal.value)
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    @pytest.mark.parametrize("blank", ["", "   ", "\n\t"])
    def test_a_blank_value_is_a_missing_credential(self, blank: str) -> None:
        with pytest.raises(SECredentialMissingError):
            self._store(self._backend(blank), SecretMask()).read_entry(self.KEY)

    def test_a_failing_keyring_is_a_keyring_error(self, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        with pytest.raises(SECredentialKeyringError):
            self._store(StandInKeyring(failing=True), SecretMask()).read_entry(self.KEY)
        assert any(record.levelno == logging.ERROR for record in caplog.records)
