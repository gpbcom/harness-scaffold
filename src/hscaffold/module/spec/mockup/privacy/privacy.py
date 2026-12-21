from __future__ import annotations

# Standard library imports
import re
from html import unescape
from logging import Logger, getLogger
from typing import ClassVar, FrozenSet, List, Optional, Pattern, Tuple

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigError
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.module.spec.mockup.privacy.enums import PrivacyKind
from hscaffold.model.module.spec.mockup.privacy.finding.finding import PrivacyFinding
from hscaffold.model.module.spec.mockup.privacy.privacy import MockupPrivacy
from hscaffold.module.spec.mockup.exception import SESpecMockupPrivacyUnreadable


class PrivacyScan:
    """Finds the real-looking personal data in the visible text of a mock-up.

    Attributes:
        SECTION (ClassVar[Tuple[str, str]]): The keys of the privacy catalogue in ``app.yaml``.
        HIDDEN_TAGS (ClassVar[FrozenSet[str]]): The elements whose content is never visible.
        VISIBLE_ATTRIBUTES (ClassVar[Tuple[str, ...]]): The attributes whose value is visible.
        COMMENT_PATTERN (ClassVar[Pattern[str]]): An HTML comment.
        TAG_PATTERN (ClassVar[Pattern[str]]): A start or end tag, with its name and attributes in groups.
        ATTRIBUTE_PATTERN (ClassVar[Pattern[str]]): One attribute, its name and value in groups.
        EMAIL_PATTERN (ClassVar[Pattern[str]]): An e-mail address, its domain in a group.
        PHONE_PATTERN (ClassVar[Pattern[str]]): An international phone number of 8 to 15 digits.
        CARD_PATTERN (ClassVar[Pattern[str]]): A run of 13 to 19 digits, with single spaces or hyphens.
        privacy (Optional[MockupPrivacy]): The privacy catalogue, once known.
        logger (Logger): The logger of the scan.

    Notes:
        - **The text found is never logged**, only the kind and the count.
    """

    SECTION: ClassVar[Tuple[str, str]] = ("spec-mockup", "privacy")
    HIDDEN_TAGS: ClassVar[FrozenSet[str]] = frozenset({"head", "script", "style", "template", "noscript"})
    VISIBLE_ATTRIBUTES: ClassVar[Tuple[str, ...]] = ("alt", "title", "placeholder", "value", "aria-label")
    COMMENT_PATTERN: ClassVar[Pattern[str]] = re.compile(r"<!--.*?(?:-->|\Z)", re.DOTALL)
    TAG_PATTERN: ClassVar[Pattern[str]] = re.compile(r"<(/?)([a-zA-Z][a-zA-Z0-9:-]*)((?:\"[^\"]*\"|'[^']*'|[^>\"'])*)>")
    ATTRIBUTE_PATTERN: ClassVar[Pattern[str]] = re.compile(
        r"([^\s=/\"'<>]+)(?:\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s\"'>]+)))?"
    )
    EMAIL_PATTERN: ClassVar[Pattern[str]] = re.compile(r"[A-Za-z0-9._%+\-]+@([A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+)")
    PHONE_PATTERN: ClassVar[Pattern[str]] = re.compile(r"(?<![\w+])\+\d(?:[ .\-()\[\]]{0,2}\d){7,14}(?!\d)")
    CARD_PATTERN: ClassVar[Pattern[str]] = re.compile(r"(?<!\d)\d(?:[ \-]?\d){12,18}(?!\d)")

    def __init__(self, catalog: Optional[MockupPrivacy] = None, logger: Optional[Logger] = None) -> None:
        """Create the scan.

        Args:
            catalog(Optional[MockupPrivacy]): The privacy catalogue, the one of ``app.yaml`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.privacy = catalog
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _luhn(self, digits: str) -> bool:
        """Check a number against the Luhn checksum.

        Args:
            digits (str): The digits only.

        Returns:
            bool: ``True`` when the checksum is valid.
        """
        self.logger.debug("Checking %d digits.", len(digits))
        total = 0
        for index, char in enumerate(reversed(digits)):
            value = int(char)
            if index % 2 == 1:
                value = value * 2 - 9 if value > 4 else value * 2
            total += value
        return total % 10 == 0

    def _attributes_text(self, attributes: str) -> List[str]:
        """Give the values of the visible attributes of a tag, in order.

        Args:
            attributes (str): The text of the tag after its name.

        Returns:
            List[str]: The unescaped, non-empty values.
        """
        values: List[str] = []
        self.logger.debug("Reading the attributes of a tag.")
        for match in self.ATTRIBUTE_PATTERN.finditer(attributes):
            if match.group(1).lower() not in self.VISIBLE_ATTRIBUTES:
                continue
            raw = next((group for group in match.groups()[1:] if group is not None), "")
            value = unescape(raw).strip()
            if value:
                values.append(value)
        return values

    def _emails(self, text: str) -> List[Tuple[int, int, PrivacyFinding]]:
        """Find the e-mail addresses on domains that are not reserved.

        Args:
            text (str): The visible text.

        Returns:
            List[Tuple[int, int, PrivacyFinding]]: The start, end and finding of each address.
        """
        found = [
            (match.start(), match.end(), PrivacyFinding(kind=PrivacyKind.EMAIL, text=match.group(0)))
            for match in self.EMAIL_PATTERN.finditer(text)
            if not self.is_reserved(match.group(1))
        ]
        self.logger.debug("Found %d e-mail addresses.", len(found))
        return found

    def _phones(self, text: str) -> List[Tuple[int, int, PrivacyFinding]]:
        """Find the international numbers without a fictional prefix.

        Args:
            text (str): The visible text.

        Returns:
            List[Tuple[int, int, PrivacyFinding]]: The start, end and finding of each number.
        """
        prefixes = tuple(self.privacy_catalog().fictional_phone_prefixes)
        found = [
            (match.start(), match.end(), PrivacyFinding(kind=PrivacyKind.PHONE, text=match.group(0)))
            for match in self.PHONE_PATTERN.finditer(text)
            if not re.sub(r"\D", "", match.group(0)).startswith(prefixes)
        ]
        self.logger.debug("Found %d phone numbers.", len(found))
        return found

    def _cards(self, text: str) -> List[Tuple[int, int, PrivacyFinding]]:
        """Find the card numbers that pass the Luhn check.

        Args:
            text (str): The visible text.

        Returns:
            List[Tuple[int, int, PrivacyFinding]]: The start, end and finding of each number.
        """
        found = [
            (match.start(), match.end(), PrivacyFinding(kind=PrivacyKind.CARD, text=match.group(0)))
            for match in self.CARD_PATTERN.finditer(text)
            if self._luhn(re.sub(r"\D", "", match.group(0)))
        ]
        self.logger.debug("Found %d card numbers.", len(found))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def privacy_catalog(self) -> MockupPrivacy:
        """Give the privacy catalogue, reading it from ``app.yaml`` the first time.

        Returns:
            MockupPrivacy: The catalogue.

        Raises:
            SESpecMockupPrivacyUnreadable: If the section is missing, unreadable or invalid.
        """
        if self.privacy is not None:
            return self.privacy
        try:
            self.privacy = MockupPrivacy.model_validate(AppConfigFile().section(*self.SECTION))
        except (SEAppConfigError, SEInvalidModelException, ValidationError) as error:
            self.logger.error("Cannot read the privacy catalogue: %s.", type(error).__name__)
            raise SESpecMockupPrivacyUnreadable(
                "Cannot read the privacy catalogue of the mock-ups.",
                "Check the spec-mockup privacy section of app.yaml.",
            ) from error
        self.logger.debug("Read the privacy catalogue.")
        return self.privacy

    def is_reserved(self, domain: str) -> bool:
        """Tell whether a domain is reserved for examples or tests.

        Args:
            domain (str): The domain, in any case.

        Returns:
            bool: ``True`` when it is, or is below, a reserved domain, or ends in a reserved top-level domain.
        """
        catalog = self.privacy_catalog()
        name = domain.strip().lower().rstrip(".")
        reserved = any(name == item or name.endswith("." + item) for item in catalog.reserved_domains)
        result = reserved or name.rsplit(".", 1)[-1] in catalog.reserved_tlds
        self.logger.debug("Judged a domain: reserved is %s.", result)
        return result

    def visible_text(self, html: str) -> str:
        """Extract the visible text of a page, in document order.

        Args:
            html (str): The page.

        Returns:
            str: The text nodes outside the hidden elements and the visible attribute values, one per line.
        """
        source = self.COMMENT_PATTERN.sub("", html)
        parts: List[str] = []
        position = 0
        while True:
            tag = self.TAG_PATTERN.search(source, position)
            if tag is None:
                break
            parts.append(unescape(source[position : tag.start()]).strip())
            position = tag.end()
            name = tag.group(2).lower()
            if tag.group(1):
                continue
            if name in self.HIDDEN_TAGS and not tag.group(3).rstrip().endswith("/"):
                closing = re.compile(r"</" + re.escape(name) + r"\s*>", re.IGNORECASE).search(source, position)
                position = closing.end() if closing else len(source)
                continue
            parts.extend(self._attributes_text(tag.group(3)))
        parts.append(unescape(source[position:]).strip())
        self.logger.debug("Extracted %d pieces of visible text.", len(parts))
        return "\n".join(part for part in parts if part)

    def scan(self, html: str) -> List[PrivacyFinding]:
        """Find the real-looking personal data in the visible text of a page.

        Args:
            html (str): The page.

        Returns:
            List[PrivacyFinding]: The findings, in order of appearance.
        """
        text = self.visible_text(html)
        accepted: List[Tuple[int, int, PrivacyFinding]] = []
        for candidate in self._emails(text) + self._phones(text) + self._cards(text):
            if all(candidate[1] <= other[0] or candidate[0] >= other[1] for other in accepted):
                accepted.append(candidate)
        accepted.sort(key=lambda item: item[0])
        findings = [item[2] for item in accepted]
        for kind in PrivacyKind:
            self.logger.info("Found %d findings of kind %s.", sum(1 for item in findings if item.kind == kind), kind)
        return findings
