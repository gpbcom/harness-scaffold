from __future__ import annotations

# Standard library imports
import hashlib
import re
from logging import getLogger
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.file.text.digest.digest import ContentDigest
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry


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

    def test_the_digest_is_sixty_four_lowercase_hexadecimal_characters(self) -> None:
        digest = ContentDigest().of(b"a\nb\n")
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", digest)

    def test_a_byte_order_mark_that_is_not_at_the_start_is_kept(self) -> None:
        assert ContentDigest().of(b"a\xef\xbb\xbfb") != ContentDigest().of(b"ab")

    @pytest.mark.parametrize("other", [b"a\nb", b"a\nb\n", b"A\nb", b""])
    def test_any_change_of_text_gives_another_digest(self, other: bytes) -> None:
        assert ContentDigest().of(b"a\nb\n\n") != ContentDigest().of(other)

    @pytest.mark.parametrize(
        ("content", "expected"),
        [
            (b"a\r\nb\r\n", b"a\nb\n"),
            (b"\xef\xbb\xbfa\r\nb", b"a\nb"),
            (b"a\rb", b"a\rb"),
            (b"a\xef\xbb\xbfb", b"a\xef\xbb\xbfb"),
            (b"", b""),
        ],
    )
    def test_normalise_returns_the_normalised_bytes(self, content: bytes, expected: bytes) -> None:
        assert ContentDigest().normalise(content) == expected

    @pytest.mark.parametrize(
        "kind",
        [
            "lf",
            "crlf",
            "bom",
            "empty",
            "bom-only",
            "large-crlf",
            "crlf-straddling-a-chunk",
            "bom-then-straddle",
            "large",
        ],
    )
    def test_of_file_equals_of_the_bytes_of_the_file(self, tmp_path: Path, kind: str) -> None:
        size = ContentDigest.CHUNK_SIZE_BYTES
        contents = {
            "lf": b"a\nb\n",
            "crlf": b"a\r\nb\r\n",
            "bom": b"\xef\xbb\xbfa\r\nb\n",
            "empty": b"",
            "bom-only": b"\xef\xbb\xbf",
            "large-crlf": b"x\r\n" * (size + 10),
            "crlf-straddling-a-chunk": b"a" * (size - 1) + b"\r\n" + b"b",
            "bom-then-straddle": b"\xef\xbb\xbf" + b"a" * (size - 4) + b"\r\n" + b"b",
            "large": b"a" * (size * 2 + 5),
        }
        content = contents[kind]
        path = tmp_path / "managed.txt"
        path.write_bytes(content)
        assert ContentDigest().of_file(path) == ContentDigest().of(content)

    def test_of_file_leaves_the_bytes_of_the_file_unchanged(self, tmp_path: Path) -> None:
        content = b"\xef\xbb\xbfa\r\nb\r\n"
        path = tmp_path / "managed.txt"
        path.write_bytes(content)
        ContentDigest().of_file(path)
        assert path.read_bytes() == content

    def test_of_file_on_a_missing_path_raises_file_not_found(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            ContentDigest().of_file(tmp_path / "missing.txt")

    def test_of_file_on_a_folder_raises_an_os_error(self, tmp_path: Path) -> None:
        with pytest.raises(OSError, match=r"."):
            ContentDigest().of_file(tmp_path)

    def test_the_logger_argument_is_kept(self) -> None:
        logger = getLogger("custom")
        assert ContentDigest(logger).logger is logger

    def test_the_logger_defaults_to_a_module_logger(self) -> None:
        assert ContentDigest().logger.name == "hscaffold.core.file.text.digest.digest"
