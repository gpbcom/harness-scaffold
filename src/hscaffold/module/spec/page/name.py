from __future__ import annotations

# Standard library imports
import re
import unicodedata
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.model.module.spec.id.id import SpecId
from hscaffold.module.spec.exception import SESpecPageRequestInvalid


class PageFileName:
    """The file name of a new page, valid on Windows, macOS and Linux.

    Attributes:
        SUFFIX (ClassVar[str]): The suffix of a page.
        NAME_CHARS_MAX (ClassVar[int]): The most characters of a file name, its suffix included.
        logger (Logger): The logger of the class.
    """

    SUFFIX: ClassVar[str] = ".md"
    NAME_CHARS_MAX: ClassVar[int] = 100

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the namer of the pages.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def slug(self, title: str) -> str:
        """Fold a title to a slug of lower-case ASCII letters, digits and dashes.

        Args:
            title (str): The title of the page.

        Returns:
            str: The slug, which is empty when the title holds no ASCII letter or digit.
        """
        folded = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode("ascii").lower()
        slug = re.sub(r"[^a-z0-9]+", "-", folded).strip("-")
        self.logger.debug("Folded the title to the slug %s.", slug)
        return slug

    def file_name(self, spec_id: SpecId, title: str) -> str:
        """Build the file name of a page.

        Args:
            spec_id (SpecId): The ID of the page.
            title (str): The title of the page.

        Returns:
            str: ``<id>-<slug>.md``, within ``NAME_CHARS_MAX`` characters.

        Raises:
            SESpecPageRequestInvalid: If the slug of the title is empty.
        """
        slug = self.slug(title)
        if not slug:
            self.logger.error("The title %r holds no ASCII letter or digit.", title)
            raise SESpecPageRequestInvalid(
                f"The title {title!r} holds no ASCII letter or digit.",
                "Give the page a title with at least one letter or digit.",
            )
        head = f"{spec_id.slug}-"
        room = self.NAME_CHARS_MAX - len(head) - len(self.SUFFIX)
        if len(slug) > room:
            window = slug[: room + 1]
            cut = window.rfind("-")
            slug = window[:cut] if cut > 0 else slug[:room]
            self.logger.warning("The file name of %s is cut to %d characters.", spec_id.text, self.NAME_CHARS_MAX)
        name = f"{head}{slug}{self.SUFFIX}"
        self.logger.info("Named the page %s.", name)
        return name
