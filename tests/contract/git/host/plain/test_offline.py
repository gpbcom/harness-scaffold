from __future__ import annotations

# Standard library imports
import socket
from typing import Tuple

# Third-party imports
import pytest


@pytest.mark.usefixtures("offline")
class TestOfflineFixture:
    def test_the_standard_library_fallback_socket_pair_still_works(self) -> None:
        fallback = getattr(socket, "_fallback_socketpair", None)
        if fallback is None:
            pytest.skip("The standard library has no fallback socket pair.")
        first, second = fallback()
        with first, second:
            first.sendall(b"x")
            assert second.recv(1) == b"x"

    @pytest.mark.parametrize("address", [("192.0.2.1", 9), ("example.com", 80), ("2001:db8::1", 9)])
    def test_a_connection_to_a_non_loopback_address_is_refused(self, address: Tuple[str, int]) -> None:
        with socket.socket() as sock:
            with pytest.raises(AssertionError):
                sock.connect(address)
            with pytest.raises(AssertionError):
                sock.connect_ex(address)
        with pytest.raises(AssertionError):
            socket.create_connection(address)
