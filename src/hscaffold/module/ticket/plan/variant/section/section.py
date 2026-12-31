from __future__ import annotations

# Standard library imports
import hashlib
import json
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.core.config.personal.variant.enums import VariantPartKind
from hscaffold.model.core.config.personal.variant.part.part import VariantPart
from hscaffold.model.core.config.personal.variant.variant import PersonalVariant


class PlanVariantSection:
    """Write and read back the lines of ``PLAN.md`` that list a personal variant (REQ-T01-14, UC-F5-12).

    Attributes:
        PREFIX (ClassVar[str]): What the head line of the section starts with.
        NONE_TEXT (ClassVar[str]): What the head line says when no variant applies.
        NONE_DIGEST (ClassVar[str]): The digest of no variant.
        HEAD_LINE (ClassVar[re.Pattern[str]]): The head line of a variant, whose group is its digest.
        PART_LINE (ClassVar[re.Pattern[str]]): The line of one part: its kind, name, version and hash.
        logger (Logger): The logger of the section.

    Notes:
        - The lines hold only pack names, relative paths, rule IDs, versions and hashes (NFR-PRIV-07).
        - The same parts always give the same text and the same digest.
    """

    PREFIX: ClassVar[str] = "**Personal variant:**"
    NONE_TEXT: ClassVar[str] = "no personal variant"
    NONE_DIGEST: ClassVar[str] = "none"
    HEAD_LINE: ClassVar[re.Pattern[str]] = re.compile(
        r"\*\*Personal variant:\*\* \d+ parts? \(variant sha256:([0-9a-f]{64})\)"
    )
    PART_LINE: ClassVar[re.Pattern[str]] = re.compile(
        r"- (workflow|override|rule) `([^`]+)`(?: version (\S+))?(?: (sha256:[0-9a-f]{64}))?"
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the section.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _line(self, part: VariantPart) -> str:
        """Write the line of one part.

        Args:
            part (VariantPart): The part.

        Returns:
            str: The line, with the version of a workflow pack and the hash when the part has one.
        """
        self.logger.debug("Writing the line of one part.")
        match part.kind:
            case VariantPartKind.WORKFLOW:
                suffix = f" {part.hash}" if part.hash else ""
                return f"- {part.kind.value} `{part.name}` version {part.version}{suffix}"
            case VariantPartKind.OVERRIDE | VariantPartKind.RULE:
                return f"- {part.kind.value} `{part.name}` {part.hash}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def digest(self, variant: Optional[PersonalVariant]) -> str:
        """Fingerprint a variant from its parts, whatever their order.

        Args:
            variant (Optional[PersonalVariant]): The variant, ``None`` when none applies.

        Returns:
            str: The hexadecimal SHA-256 of the sorted parts, ``NONE_DIGEST`` for ``None``.
        """
        if variant is None:
            self.logger.debug("Fingerprinted no variant.")
            return self.NONE_DIGEST
        parts = sorted(variant.parts, key=lambda part: (part.kind.value, part.name))
        text = json.dumps(
            [part.model_dump(mode="json") for part in parts],
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        )
        self.logger.debug("Fingerprinted %d parts.", len(parts))
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def lines(self, variant: Optional[PersonalVariant]) -> List[str]:
        """Write the lines of the section.

        Args:
            variant (Optional[PersonalVariant]): The variant, ``None`` when none applies.

        Returns:
            List[str]: The head line, then one line per part in the order of the variant.
        """
        if variant is None:
            self.logger.debug("Wrote the section of no variant.")
            return [f"{self.PREFIX} {self.NONE_TEXT}"]
        count = len(variant.parts)
        noun = "part" if count == 1 else "parts"
        head = f"{self.PREFIX} {count} {noun} (variant sha256:{self.digest(variant)})"
        self.logger.debug("Wrote the section of %d parts.", count)
        return [head, *(self._line(part) for part in variant.parts)]

    def recorded(self, lines: Sequence[str]) -> str:
        """Read the recorded digest back from the lines of a plan.

        Args:
            lines (Sequence[str]): The lines of the plan.

        Returns:
            str: The digest of the first head line, ``NONE_DIGEST`` when no head line holds one.
        """
        matches = (self.HEAD_LINE.fullmatch(line.rstrip()) for line in lines if line.startswith(self.PREFIX))
        digest = next((found.group(1) for found in matches if found), self.NONE_DIGEST)
        self.logger.debug("Read the recorded digest among %d lines.", len(lines))
        return digest

    def personal_workflow(self, lines: Sequence[str]) -> Optional[str]:
        """Read the personal workflow pack back from the lines of a plan.

        Args:
            lines (Sequence[str]): The lines of the plan.

        Returns:
            Optional[str]: The name on the first workflow line that has a hash, else ``None``.

        Notes:
            - A workflow line with no hash is that of an installed pack, not of a personal one.
        """
        matches = (self.PART_LINE.fullmatch(line.rstrip()) for line in lines)
        name = next(
            (
                found.group(2)
                for found in matches
                if found and found.group(1) == VariantPartKind.WORKFLOW.value and found.group(4)
            ),
            None,
        )
        self.logger.debug("Looked for a personal workflow among %d lines.", len(lines))
        return name

    def describe(self, variant: Optional[PersonalVariant]) -> List[str]:
        """Describe a variant for the person.

        Args:
            variant (Optional[PersonalVariant]): The variant, ``None`` when none applies.

        Returns:
            List[str]: The count, then one indented line per part in the order of the variant.
        """
        if variant is None:
            self.logger.debug("Described no variant.")
            return ["Personal variant: none"]
        described = [f"Personal variant: {len(variant.parts)} part(s)"]
        for part in variant.parts:
            fields = [part.kind.value, part.name, part.version, part.hash]
            described.append("  " + " ".join(field for field in fields if field))
        self.logger.debug("Described %d parts.", len(variant.parts))
        return described
