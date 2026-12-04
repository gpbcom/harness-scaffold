from __future__ import annotations

# Standard library imports
import hashlib
from typing import ClassVar


class ContentDigest:
    """The digest of a managed file's content, as written in the manifest.

    Attributes:
        ALGORITHM (str): The name of the hash algorithm.
        PREFIX (str): The text that starts every digest.

    Notes:
        - The content is normalised first: every CRLF becomes LF and one leading UTF-8 byte order mark is removed.
        - A lone CR is kept.
    """

    ALGORITHM: ClassVar[str] = "sha256"
    PREFIX: ClassVar[str] = "sha256:"

    def __init__(self) -> None:
        """Create the hasher."""

    ############################
    # Publicly Exposed Methods #
    ############################

    def of(self, content: bytes) -> str:
        """Compute the digest of some content.

        Args:
            content (bytes): The bytes of the file.

        Returns:
            str: ``sha256:`` followed by the lowercase hexadecimal SHA-256 of the normalised content.
        """
        return self.PREFIX + hashlib.sha256(content.removeprefix(b"\xef\xbb\xbf").replace(b"\r\n", b"\n")).hexdigest()
