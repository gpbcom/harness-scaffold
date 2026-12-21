from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from keyring.backend import KeyringBackend
from keyring.errors import KeyringError, PasswordDeleteError


class StandInKeyring(KeyringBackend):
    """An in-memory keyring that stands in for the operating system's one.

    With ``failing`` set, every call is recorded and then raises ``KeyringError``. Its priority is below every
    keyring of the library, so that keyring's detection never picks it once a test has left no keyring set.
    """

    priority = -2

    def __init__(self, failing: bool = False) -> None:
        super().__init__()
        self.failing = failing
        self.entries: Dict[Tuple[str, str], str] = {}
        self.calls: List[str] = []

    def _fail(self, method: str) -> None:
        self.calls.append(method)
        if self.failing:
            raise KeyringError("The stand-in keyring was told to fail.")

    def get_password(self, service: str, username: str) -> Optional[str]:
        self._fail("get_password")
        return self.entries.get((service, username))

    def set_password(self, service: str, username: str, password: str) -> None:
        self._fail("set_password")
        self.entries[(service, username)] = password

    def delete_password(self, service: str, username: str) -> None:
        self._fail("delete_password")
        if (service, username) not in self.entries:
            raise PasswordDeleteError("No such entry.")
        del self.entries[(service, username)]
