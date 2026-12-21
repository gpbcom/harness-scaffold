from __future__ import annotations

from typing import Type

import keyring
import keyring.core
import pytest
from keyring.backend import KeyringBackend
from keyring.backends.fail import Keyring as NoKeyring
from keyring.backends.null import Keyring as NullKeyring

from tests.core.credential.keyring.refusing_keyring import RefusingKeyring
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestPriority:
    @pytest.mark.parametrize("stand_in", [StandInKeyring, RefusingKeyring])
    def test_a_test_keyring_ranks_below_every_keyring_of_the_library(self, stand_in: Type[KeyringBackend]) -> None:
        assert stand_in.priority < NullKeyring.priority
        assert stand_in.priority < NoKeyring.priority

    def test_the_keyring_detection_never_picks_a_test_keyring(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(keyring.core, "_keyring_backend", None)

        detected = keyring.get_keyring()

        assert not isinstance(detected, (StandInKeyring, RefusingKeyring))
