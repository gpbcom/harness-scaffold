from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.module.spec.id.id import SpecId
from hscaffold.model.module.spec.kind.enums import SpecOwnerKind
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.module.spec.page.id.record import RetiredIdRecord


class SpecIdAllocator:
    """The next free ID of a kind and owner.

    Attributes:
        README_NAME (ClassVar[str]): The name of the folder README.
        record (RetiredIdRecord): The record of the IDs already given.
        logger (Logger): Logger instance.

    Notes:
        - **It only reads and takes no lock**: the caller holds an ``IdAllocationLock``.
    """

    README_NAME: ClassVar[str] = "README.md"

    def __init__(self, record: Optional[RetiredIdRecord] = None, logger: Optional[Logger] = None) -> None:
        """Create the allocator.

        Args:
            record (Optional[RetiredIdRecord]): The record of given IDs, a new one when ``None``.
            logger (Optional[Logger]): Logger instance.
        """
        self.record = record if record else RetiredIdRecord()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _pattern(self, kind: SpecKind, owner: Optional[str]) -> str:
        """Build the pattern of an ID of a kind and owner, without its anchor.

        Args:
            kind (SpecKind): The kind.
            owner (Optional[str]): The owner, or ``None``.

        Returns:
            str: A pattern whose group 1 is the number.
        """
        self.logger.debug("Building the ID pattern of %s.", kind.code)
        head = re.escape(kind.prefix)
        if owner is not None:
            head = f"{head}-{re.escape(owner)}-"
        return f"{head}([0-9]+)(?![A-Za-z0-9])"

    def _number(self, text: str, pattern: str) -> Optional[int]:
        """Read the number of the ID that starts a text.

        Args:
            text (str): An ID or a file name.
            pattern (str): The pattern of the kind and owner.

        Returns:
            Optional[int]: The number, or ``None`` when the text does not start with such an ID.
        """
        match = re.match(pattern, text, re.IGNORECASE)
        self.logger.debug("Looked for an ID in %r: %s.", text, "found" if match else "none")
        return int(match.group(1)) if match else None

    def _names(self, kind: SpecKind, folder: Path) -> List[str]:
        """List the file names that may hold an ID.

        Args:
            kind (SpecKind): The kind.
            folder (Path): The specifications folder.

        Returns:
            List[str]: The names in the folder, and in its sub-folders for a kind without an owner.
        """
        if not folder.is_dir():
            self.logger.debug("No folder %s to read.", folder)
            return []
        paths = folder.rglob("*") if kind.owner == SpecOwnerKind.NONE else folder.iterdir()
        return [path.name for path in paths if path.is_file()]

    ############################
    # Publicly Exposed Methods #
    ############################

    def parse(self, text: str, kind: SpecKind, owner: Optional[str]) -> Optional[SpecId]:
        """Read the ID that starts a text.

        Args:
            text (str): An ID, such as ``BR-F4-07``, or a file name, such as ``br-f4-07-x.md``.
            kind (SpecKind): The kind the ID must be of.
            owner (Optional[str]): The owner the ID must have, or ``None``.

        Returns:
            Optional[SpecId]: The ID, or ``None`` when the text starts with none of the kind and owner.
        """
        number = self._number(text, self._pattern(kind, owner))
        if number is None or number < SpecId.NUMBER_MIN:
            self.logger.debug("No ID of %s in %r.", kind.code, text)
            return None
        return SpecId(prefix=kind.prefix, owner=owner, number=number, digits=kind.digits)

    def next_id(self, kind: SpecKind, owner: Optional[str], folder: Path) -> SpecId:
        """Find the next free ID of a kind and owner.

        Args:
            kind (SpecKind): The kind.
            owner (Optional[str]): The owner, or ``None``.
            folder (Path): The specifications folder.

        Returns:
            SpecId: The highest number found plus one, or 1 when there is none.

        Raises:
            SESpecIdRecordUnreadable: If the record cannot be read.
        """
        pattern = self._pattern(kind, owner)
        numbers: List[int] = []
        for name in self._names(kind, folder) + self.record.read(folder):
            number = self._number(name, pattern)
            if number is not None:
                numbers.append(number)
        readme = folder / self.README_NAME
        if readme.is_file():
            try:
                text = readme.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                self.logger.warning("The README %s cannot be read.", readme)
                text = ""
            numbers.extend(int(found) for found in re.findall(f"(?<![A-Za-z0-9]){pattern}", text, re.IGNORECASE))
        chosen = SpecId(prefix=kind.prefix, owner=owner, number=max(numbers, default=0) + 1, digits=kind.digits)
        self.logger.info("The next free ID of %s is %s.", kind.code, chosen.text)
        return chosen
