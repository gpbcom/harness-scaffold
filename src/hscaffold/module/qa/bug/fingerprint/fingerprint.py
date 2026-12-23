from __future__ import annotations

# Standard library imports
import hashlib
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional

# First-party imports
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.module.qa.bug.exception import SEBugFingerprintUnfiled


class BugFingerprint:
    """The stable fingerprint of a finding (E-F8-04).

    Attributes:
        PREFIXES (ClassVar[Dict[FindingKind, str]]): The prefix of each kind that is filed.
        DIGITS (ClassVar[int]): The number of hexadecimal digits kept from the hash.
        REPLAY_COMMAND (ClassVar[str]): The command that replays a finding, with a ``fingerprint`` field.
        UUID_PATTERN (ClassVar[str]): What a UUID looks like.
        DATE_PATTERN (ClassVar[str]): What an ISO date, with an optional time, looks like.
        HEX_PATTERN (ClassVar[str]): What a run of eight or more hexadecimal characters holding a digit looks like.
        NUMBER_PATTERN (ClassVar[str]): What a number, with its decimals and separators, looks like.
        logger (Logger): The logger of the fingerprint.

    Notes:
        - Pure and deterministic: the same inputs give the same value.
    """

    PREFIXES: ClassVar[Dict[FindingKind, str]] = {
        FindingKind.BUG: "bug",
        FindingKind.USABILITY_ISSUE: "ux",
        FindingKind.AMBIGUITY: "amb",
        FindingKind.TEST_DEFECT: "td",
    }
    DIGITS: ClassVar[int] = 16
    REPLAY_COMMAND: ClassVar[str] = "hscaffold qa replay {fingerprint}"
    UUID_PATTERN: ClassVar[str] = r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b"
    DATE_PATTERN: ClassVar[str] = r"\b\d{4}-\d{2}-\d{2}(?:[t ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:z|[+-]\d{2}:?\d{2})?)?"
    HEX_PATTERN: ClassVar[str] = r"\b(?=[0-9a-f]*\d)[0-9a-f]{8,}\b"
    NUMBER_PATTERN: ClassVar[str] = r"(?<![\w-])\d+(?:[.,]\d+)*(?!\w)"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the fingerprint.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def normalise(self, text: str, run_tag: Optional[str] = None) -> str:
        """Normalise a text so that what changes from run to run no longer shows.

        Args:
            text (str): The text.
            run_tag (Optional[str]): The tag of the run, replaced by ``<run>`` when given.

        Returns:
            str: The stripped, lower-cased text, with white space collapsed, the run tag, dates, identifiers and
                numbers replaced by placeholders.
        """
        result = re.sub(r"\s+", " ", text.strip().lower())
        if run_tag:
            result = result.replace(run_tag.lower(), "<run>")
        result = re.sub(self.DATE_PATTERN, "<date>", result)
        result = re.sub(self.UUID_PATTERN, "<id>", result)
        result = re.sub(self.HEX_PATTERN, "<id>", result)
        result = re.sub(self.NUMBER_PATTERN, "<n>", result)
        self.logger.debug("Normalised a text of %d characters.", len(text))
        return result

    def compute(
        self,
        kind: FindingKind,
        reference: str,
        persona: str,
        surface: str,
        symptom: str,
        run_tag: Optional[str] = None,
    ) -> str:
        """Compute the fingerprint of a finding.

        Args:
            kind (FindingKind): The kind of finding.
            reference (str): The specification reference.
            persona (str): The persona slug.
            surface (str): The surface, written as in E-F8-04.
            symptom (str): The symptom.
            run_tag (Optional[str]): The tag of the run, left out of the value.

        Returns:
            str: The kind prefix, a dash and the first hexadecimal digits of the SHA-256 of the normalised parts.

        Raises:
            SEBugFingerprintUnfiled: When the finding is not yet delivered.
        """
        if kind not in self.PREFIXES:
            self.logger.error("A finding of kind %s gets no fingerprint.", kind.value)
            raise SEBugFingerprintUnfiled(
                f"A finding of kind {kind.value!r} gets no fingerprint.",  # noqa: E501
                "File the finding once its item is delivered.",
            )
        parts = [
            kind.value,
            self.normalise(reference, run_tag),
            self.normalise(persona, run_tag),
            self.normalise(surface, run_tag),
            self.normalise(symptom, run_tag),
        ]
        digest = hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()
        value = f"{self.PREFIXES[kind]}-{digest[: self.DIGITS]}"
        self.logger.debug("Computed the fingerprint %s.", value)
        return value

    def replay(self, fingerprint: str) -> str:
        """Give the command that replays a finding.

        Args:
            fingerprint (str): The fingerprint.

        Returns:
            str: The replay command.
        """
        return self.REPLAY_COMMAND.format(fingerprint=fingerprint)
