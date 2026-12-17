from __future__ import annotations

from typing import List, Optional

from keyring.backend import KeyringBackend


class RefusingKeyring(KeyringBackend):
    """A keyring that fails the test on any call, to prove the keyring is never used."""

    priority = 1

    def __init__(self) -> None:
        super().__init__()
        self.calls: List[str] = []

    def get_password(self, service: str, username: str) -> Optional[str]:
        self.calls.append("get_password")
        raise AssertionError("The keyring was called.")

    def set_password(self, service: str, username: str, password: str) -> None:
        self.calls.append("set_password")
        raise AssertionError("The keyring was called.")

    def delete_password(self, service: str, username: str) -> None:
        self.calls.append("delete_password")
        raise AssertionError("The keyring was called.")
