from __future__ import annotations

# Standard library imports
import hashlib
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Mapping, Optional, Sequence

# First-party imports
from hscaffold.core.file.text.exception import (
    SETextFileLeftoverStuck,
    SETextFileUnreadable,
    SETextFileUnwritable,
)


class TextFile:
    """The text files of a project and of the engine: read, written, replaced and hashed by this class only.

    Attributes:
        BYTE_ORDER_MARK (ClassVar[str]): The byte order mark removed from the start of a text.
        BYTE_ORDER_MARK_BYTES (ClassVar[bytes]): The same byte order mark, in UTF-8.
        ENCODING (ClassVar[str]): The encoding of every file.
        LINE_END (ClassVar[str]): The only line end of a text.
        TEMPORARY_SUFFIX (ClassVar[str]): The suffix of the temporary file written beside a replaced one.
        DIGEST_PREFIX (ClassVar[str]): The text that starts every digest.
        CHUNK_SIZE_BYTES (ClassVar[int]): The size of the chunks a file is hashed in.
        logger (Logger): The logger of the file.

    Notes:
        - **No text and no exception message is ever logged**, only paths, counts and type names.
        - Bytes are read and written, so that no system translates a line end.
        - ``write`` writes in place. ``replace``, ``replace_text`` and ``replace_all`` go through a temporary file and
          ``os.replace``, so that a kill never leaves a half-written file (BR-F1-05, NFR-REL-04).
        - **A digest keeps a lone CR, while ``normalise`` turns it into a line feed**: the hashes already recorded in
          the manifests of projects depend on it.
    """

    BYTE_ORDER_MARK: ClassVar[str] = "\ufeff"
    BYTE_ORDER_MARK_BYTES: ClassVar[bytes] = b"\xef\xbb\xbf"
    ENCODING: ClassVar[str] = "utf-8"
    LINE_END: ClassVar[str] = "\n"
    TEMPORARY_SUFFIX: ClassVar[str] = ".hscaffold-tmp"
    DIGEST_PREFIX: ClassVar[str] = "sha256:"
    CHUNK_SIZE_BYTES: ClassVar[int] = 65536

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader and writer of text files.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unwritable(self, path: Path) -> SETextFileUnwritable:
        """Build the exception of a file that cannot be written.

        Args:
            path (Path): The file.

        Returns:
            SETextFileUnwritable: The exception to raise.
        """
        return SETextFileUnwritable(
            f"Cannot write {path}.",
            "Check that the folder exists and that you may write to it.",
        )

    def _put_back(self, done: Dict[Path, Optional[bytes]], temporary: List[Path]) -> None:
        """Put the replaced files back, remove the new ones and every temporary file.

        Args:
            done (Dict[Path, Optional[bytes]]): The files already replaced, with their previous bytes or ``None``.
            temporary (List[Path]): The temporary files that may still exist.
        """
        for path, previous in done.items():
            try:
                if previous is None:
                    path.unlink(missing_ok=True)
                else:
                    path.write_bytes(previous)
            except OSError as error:
                self.logger.warning("Could not put back %s: %s.", path, type(error).__name__)
        for path in temporary:
            try:
                path.unlink(missing_ok=True)
            except OSError as error:
                self.logger.warning("Could not remove %s: %s.", path, type(error).__name__)
        self.logger.debug("Put back %d files.", len(done))

    ############################
    # Publicly Exposed Methods #
    ############################

    def normalise(self, text: str) -> str:
        """Remove one leading byte order mark and turn every line end into a line feed.

        Args:
            text (str): The text to normalise.

        Returns:
            str: The text, with nothing else changed.
        """
        self.logger.debug("Normalising a text of %d characters.", len(text))
        if text.startswith(self.BYTE_ORDER_MARK):
            text = text[len(self.BYTE_ORDER_MARK) :]
        return text.replace("\r\n", self.LINE_END).replace("\r", self.LINE_END)

    def read(self, path: Path) -> str:
        """Read a file as strict UTF-8 and normalise its text.

        Args:
            path (Path): The file to read.

        Returns:
            str: The normalised text.

        Raises:
            SETextFileUnreadable: If the path does not exist, is a folder, cannot be read or is not UTF-8.
        """
        self.logger.debug("Reading %s.", path)
        try:
            text = path.read_bytes().decode(self.ENCODING)
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SETextFileUnreadable(
                f"Cannot read {path}.",
                "Check that it is a file in UTF-8 that you may read.",
            ) from error
        self.logger.info("Read %s.", path)
        return self.normalise(text)

    def write(self, path: Path, text: str) -> None:
        """Write a normalised text in place as UTF-8 bytes, creating the missing parent folders.

        Args:
            path (Path): The file to write.
            text (str): The text to write.

        Raises:
            SETextFileUnwritable: If the file cannot be written.
        """
        self.logger.debug("Writing %s.", path)
        data = self.normalise(text).encode(self.ENCODING)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        except OSError as error:
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            raise self._unwritable(path) from error
        self.logger.info("Wrote %s.", path)

    def temporary_path(self, path: Path) -> Path:
        """Return the temporary file of a file, in its own folder.

        Args:
            path (Path): The file to replace.

        Returns:
            Path: The file's name followed by ``TEMPORARY_SUFFIX``.
        """
        return path.with_name(path.name + self.TEMPORARY_SUFFIX)

    def replace(self, path: Path, content: bytes) -> bool:
        """Replace a file through a temporary file and a rename, creating the missing parent folders.

        Args:
            path (Path): The file to replace.
            content (bytes): The exact bytes to hold.

        Returns:
            bool: ``True`` when the file was written, ``False`` when it already held the bytes.

        Raises:
            SETextFileUnwritable: If the file or its folders cannot be written, and then the file is as it was.
        """
        temporary = self.temporary_path(path)
        try:
            if path.is_file() and path.read_bytes() == content:
                self.logger.debug("%s already holds the bytes.", path)
                return False
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary.write_bytes(content)
            os.replace(temporary, path)
        except OSError as error:
            if temporary.is_file():
                self.logger.warning("Removing the temporary file %s.", temporary)
                temporary.unlink(missing_ok=True)
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            raise self._unwritable(path) from error
        self.logger.info("Wrote %s (%d bytes).", path, len(content))
        return True

    def replace_text(self, path: Path, text: str) -> bool:
        """Replace a file with a normalised text, as ``replace`` does with bytes.

        Args:
            path (Path): The file to replace.
            text (str): The text to hold.

        Returns:
            bool: ``True`` when the file was written, ``False`` when it already held the text.
        """
        return self.replace(path, self.normalise(text).encode(self.ENCODING))

    def replace_all(self, texts: Mapping[Path, str]) -> None:
        """Replace a set of files, all or none, each text written exactly as it is given.

        Args:
            texts (Mapping[Path, str]): The text of each file, written in the order given.

        Raises:
            SETextFileUnwritable: When one write fails, after every file is back as it was.

        Notes:
            - **It never creates a folder**: a missing parent folder is a failure.
        """
        done: Dict[Path, Optional[bytes]] = {}
        temporary: List[Path] = []
        for path, text in texts.items():
            sibling = self.temporary_path(path)
            try:
                previous = path.read_bytes() if path.is_file() else None
                temporary.append(sibling)
                sibling.write_bytes(text.encode(self.ENCODING))
                os.replace(sibling, path)
            except OSError as error:
                self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
                self._put_back(done, temporary)
                raise SETextFileUnwritable(
                    f"Cannot write {path}: {type(error).__name__}.",
                    "Check that the folder exists and can be written, then run the command again.",
                ) from error
            done[path] = previous
            self.logger.debug("Wrote %s.", path)
        self.logger.info("Wrote %d files.", len(done))

    def remove(self, path: Path) -> None:
        """Remove a file, a missing one being ignored.

        Args:
            path (Path): The file to remove.

        Raises:
            SETextFileUnwritable: If the file cannot be removed.
        """
        try:
            path.unlink(missing_ok=True)
        except OSError as error:
            self.logger.error("Cannot remove %s: %s.", path, type(error).__name__)
            raise SETextFileUnwritable(
                f"Cannot remove {path}.",
                "Check that you may write to its folder.",
            ) from error
        self.logger.info("Removed %s.", path)

    def remove_leftovers(self, root: Path, files: Sequence[str]) -> List[Path]:
        """Remove the temporary files an interrupted run left.

        Args:
            root (Path): The folder the relative paths start from.
            files (Sequence[str]): The relative POSIX paths the run writes.

        Returns:
            List[Path]: The removed paths, in the order of ``files``.

        Raises:
            SETextFileLeftoverStuck: If a leftover cannot be removed.
        """
        removed: List[Path] = []
        for relative in files:
            leftover = self.temporary_path(root / relative)
            if not leftover.is_file():
                continue
            try:
                leftover.unlink()
            except OSError as error:
                self.logger.error("Cannot remove %s: %s.", leftover, type(error).__name__)
                raise SETextFileLeftoverStuck(
                    f"Cannot remove the leftover file {leftover}.",
                    "Remove it by hand, then run the setup again.",
                ) from error
            self.logger.debug("Removed the leftover %s.", leftover)
            removed.append(leftover)
        self.logger.info("Removed %d leftover files.", len(removed))
        return removed

    def digest(self, content: bytes) -> str:
        """Compute the digest of some content, as written in the manifest.

        Args:
            content (bytes): The bytes of the file.

        Returns:
            str: ``sha256:`` and the lowercase SHA-256 of the content without one leading byte order mark and with
                every CRLF turned into LF.
        """
        self.logger.debug("Hashing %d bytes.", len(content))
        data = content.removeprefix(self.BYTE_ORDER_MARK_BYTES).replace(b"\r\n", b"\n")
        return self.DIGEST_PREFIX + hashlib.sha256(data).hexdigest()

    def digest_of(self, path: Path) -> str:
        """Compute the digest of a file, reading it in chunks.

        Args:
            path (Path): The file to hash.

        Returns:
            str: The same value as ``digest`` gives for the bytes of the file.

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
                    data = data.removeprefix(self.BYTE_ORDER_MARK_BYTES)
                    first = False
                carry = b"\r" if data.endswith(b"\r") else b""
                if carry:
                    data = data[:-1]
                hasher.update(data.replace(b"\r\n", b"\n"))
                chunk = handle.read(self.CHUNK_SIZE_BYTES)
        hasher.update(carry)
        self.logger.info("Hashed %s.", path)
        return self.DIGEST_PREFIX + hasher.hexdigest()
