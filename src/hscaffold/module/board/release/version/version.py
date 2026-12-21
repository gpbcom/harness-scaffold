from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Optional, Sequence, Tuple

# First-party imports
from hscaffold.module.board.release.exception import SEReleaseVersionRefused


class ReleaseVersions:
    """Parse, order and choose the versions of a release (UC-F6-06).

    Attributes:
        FIRST_VERSION (ClassVar[str]): The version of the first release, when no tag exists.
        TAG_PREFIX (ClassVar[str]): The prefix of a version tag.
        VERSION_PATTERN (ClassVar[str]): The pattern of a version, three dot-separated runs of ASCII digits.
        ACTION (ClassVar[str]): The action a refused version suggests.
        logger (Logger): The logger of the versions.

    Notes:
        - A tag that is not ``v`` followed by a version is ignored.
        - Versions are compared as numbers, never as text.
    """

    FIRST_VERSION: ClassVar[str] = "0.1.0"
    TAG_PREFIX: ClassVar[str] = "v"
    VERSION_PATTERN: ClassVar[str] = r"([0-9]+)\.([0-9]+)\.([0-9]+)"
    ACTION: ClassVar[str] = "Give a version written x.y.z, above the last tag."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the versions helper.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _tag_version(self, tag: str) -> Optional[Tuple[int, int, int]]:
        """Read the version of a tag.

        Args:
            tag (str): The tag name.

        Returns:
            Optional[Tuple[int, int, int]]: The version, ``None`` when the tag is no ``v<x.y.z>`` tag.
        """
        found = re.fullmatch(re.escape(self.TAG_PREFIX) + self.VERSION_PATTERN, tag)
        if found is None:
            self.logger.debug("The tag is no version tag and is ignored.")
            return None
        return int(found.group(1)), int(found.group(2)), int(found.group(3))

    ############################
    # Publicly Exposed Methods #
    ############################

    def parse(self, text: str) -> Tuple[int, int, int]:
        """Read a version.

        Args:
            text (str): The version, written ``x.y.z``.

        Returns:
            Tuple[int, int, int]: The major, minor and patch numbers.

        Raises:
            SEReleaseVersionRefused: If the text is not three dot-separated runs of digits.
        """
        found = re.fullmatch(self.VERSION_PATTERN, text)
        if found is None:
            self.logger.error("The version %r is not written x.y.z.", text)
            raise SEReleaseVersionRefused(f"Invalid version: {text!r}.", self.ACTION)
        return int(found.group(1)), int(found.group(2)), int(found.group(3))

    def last_tag(self, tags: Sequence[str]) -> Optional[str]:
        """Find the highest version tag.

        Args:
            tags (Sequence[str]): The tag names.

        Returns:
            Optional[str]: The highest ``v<x.y.z>`` tag in numeric order, ``None`` when none matches.
        """
        best: Optional[str] = None
        best_version: Optional[Tuple[int, int, int]] = None
        for tag in tags:
            version = self._tag_version(tag)
            if version is not None and (best_version is None or version > best_version):
                best, best_version = tag, version
        self.logger.debug("The last tag is %s.", best)
        return best

    def choose(self, wanted: Optional[str], tags: Sequence[str]) -> str:
        """Choose the version to release.

        Args:
            wanted (Optional[str]): The version asked for, ``None`` for the next minor.
            tags (Sequence[str]): The tag names.

        Returns:
            str: The version, written ``x.y.z``.

        Raises:
            SEReleaseVersionRefused: If ``wanted`` is malformed, or at or below an existing tag.
        """
        last = self.last_tag(tags)
        last_version = self._tag_version(last) if last else None
        if wanted is None:
            if last_version is None:
                self.logger.info("No version tag exists, the first version is %s.", self.FIRST_VERSION)
                return self.FIRST_VERSION
            chosen = f"{last_version[0]}.{last_version[1] + 1}.0"
            self.logger.info("The next minor version is %s.", chosen)
            return chosen
        version = self.parse(wanted)
        if last is not None and last_version is not None and version <= last_version:
            clash = next((tag for tag in tags if self._tag_version(tag) == version), last)
            self.logger.error("The version %s is at or below the tag %s.", wanted, clash)
            raise SEReleaseVersionRefused(
                f"The version {wanted} clashes with the tag {clash}.",  # noqa: E501
                f"Give a version above {last}.",
            )
        self.logger.info("The version %s is above every tag.", wanted)
        return wanted
