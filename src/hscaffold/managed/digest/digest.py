from __future__ import annotations

# Standard library imports
import hashlib
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional


class ContentDigest:
    """The digest of a managed file's content, as written in the manifest.

    Attributes:
        ALGORITHM (str): The name of the hash algorithm.
        PREFIX (str): The text that starts every digest.
        BYTE_ORDER_MARK (bytes): The UTF-8 byte order mark removed from the start of the content.
        CHUNK_SIZE_BYTES (int): The size of the chunks a file is read in.
        logger (Logger): The logger of the class.

    Notes:
        - The content is normalised first: every CRLF becomes LF and one leading UTF-8 byte order mark is removed.
        - A lone CR is kept.
        - The content of a file is never logged.
    """

    ALGORITHM: ClassVar[str] = "sha256"
    PREFIX: ClassVar[str] = "sha256:"
    BYTE_ORDER_MARK: ClassVar[bytes] = b"\xef\xbb\xbf"
    CHUNK_SIZE_BYTES: ClassVar[int] = 65536

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the hasher.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def normalise(self, content: bytes) -> bytes:
        """Normalise some content before it is hashed.

        Args:
            content (bytes): The bytes of the file.

        Returns:
            bytes: The content without one leading byte order mark and with every CRLF turned to LF.
        """
        return content.removeprefix(self.BYTE_ORDER_MARK).replace(b"\r\n", b"\n")

    def of(self, content: bytes) -> str:
        """Compute the digest of some content.

        Args:
            content (bytes): The bytes of the file.

        Returns:
            str: ``sha256:`` followed by the lowercase hexadecimal SHA-256 of the normalised content.
        """
        digest = self.PREFIX + hashlib.sha256(self.normalise(content)).hexdigest()
        self.logger.debug("Hashed %d bytes.", len(content))
        return digest

    def of_file(self, path: Path) -> str:
        """Compute the digest of a file, reading it in chunks.

        Args:
            path (Path): The file to hash.

        Returns:
            str: The same value as ``of`` gives for the bytes of the file.

        Notes:
            - A trailing CR of a chunk is carried to the next one, so a CRLF split across two chunks is one line ending.
            - An ``OSError`` from opening or reading the file reaches the caller.
        """
        hasher = hashlib.sha256()
        carry = b""
        first = True
        self.logger.debug("Hashing %s in chunks of %d bytes.", path, self.CHUNK_SIZE_BYTES)
        with open(path, "rb") as handle:
            chunk = handle.read(self.CHUNK_SIZE_BYTES)
            while chunk:
                data = carry + chunk
                if first:
                    data = data.removeprefix(self.BYTE_ORDER_MARK)
                    first = False
                carry = b"\r" if data.endswith(b"\r") else b""
                if carry:
                    data = data[:-1]
                hasher.update(data.replace(b"\r\n", b"\n"))
                chunk = handle.read(self.CHUNK_SIZE_BYTES)
        hasher.update(carry)
        self.logger.info("Hashed %s.", path)
        return self.PREFIX + hasher.hexdigest()
