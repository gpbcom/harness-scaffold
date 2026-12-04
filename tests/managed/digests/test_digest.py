from __future__ import annotations

# Standard library imports
import hashlib
import re

# Third-party imports
import pytest

# First-party imports
from hscaffold.managed.digests.digest import ContentDigest
from hscaffold.models.managed.manifest_entries.manifest_entry import ManifestEntry


class TestContentDigest:
    @pytest.mark.parametrize("content", [b"", b"abc"])
    def test_the_digest_is_the_prefixed_sha256_of_the_content(self, content: bytes) -> None:
        assert ContentDigest().of(content) == "sha256:" + hashlib.sha256(content).hexdigest()

    @pytest.mark.parametrize("content", [b"a\r\nb\r\n", b"\xef\xbb\xbfa\nb\n", b"\xef\xbb\xbfa\r\nb\r\n"])
    def test_crlf_and_a_leading_byte_order_mark_do_not_change_the_digest(self, content: bytes) -> None:
        assert ContentDigest().of(content) == ContentDigest().of(b"a\nb\n")

    def test_a_lone_carriage_return_is_kept(self) -> None:
        assert ContentDigest().of(b"a\rb") != ContentDigest().of(b"a\nb")

    def test_the_digest_matches_the_manifest_hash_pattern(self) -> None:
        assert re.fullmatch(ManifestEntry.HASH_PATTERN, ContentDigest().of(b"abc"))

    def test_the_same_bytes_give_the_same_digest(self) -> None:
        assert ContentDigest().of(b"same") == ContentDigest().of(b"same")

    def test_different_bytes_give_different_digests(self) -> None:
        assert ContentDigest().of(b"one") != ContentDigest().of(b"two")
