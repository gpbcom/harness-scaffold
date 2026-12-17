from __future__ import annotations

import os
import secrets
from typing import Iterator

import pytest

from hscaffold.core.credential.exception import SECredentialMissingError
from hscaffold.core.credential.store import CredentialStore
from hscaffold.model.core.credential.enums import CredentialName, CredentialSource


@pytest.mark.skipif(
    os.environ.get("HSCAFFOLD_REAL_KEYRING") != "1",
    reason="The real keyring is touched only when HSCAFFOLD_REAL_KEYRING is 1.",
)
class TestRealKeyring:
    @pytest.fixture
    def store(self) -> Iterator[CredentialStore]:
        found = CredentialStore(environment={})
        found.delete_token(CredentialName.GITHUB)
        yield found
        found.delete_token(CredentialName.GITHUB)

    def test_a_token_saved_in_the_real_keyring_is_read_back(self, store: CredentialStore) -> None:
        token = secrets.token_hex(16)
        store.save_token(CredentialName.GITHUB, token)
        read = store.read_token(CredentialName.GITHUB)
        assert read.secret() == token
        assert read.source == CredentialSource.KEYRING

    def test_a_token_is_removed_once_and_then_reported_missing(self, store: CredentialStore) -> None:
        store.save_token(CredentialName.GITHUB, secrets.token_hex(16))
        assert store.delete_token(CredentialName.GITHUB) is True
        assert store.delete_token(CredentialName.GITHUB) is False
        with pytest.raises(SECredentialMissingError):
            store.read_token(CredentialName.GITHUB)
