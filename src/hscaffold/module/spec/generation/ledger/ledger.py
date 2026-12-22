from __future__ import annotations

# Standard library imports
import json
import os
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.generation.ledger.ledger import GenerationLedger
from hscaffold.module.spec.generation.exception import (
    SESpecGenerationLedgerUnreadable,
    SESpecGenerationLedgerUnwritable,
)


class GenerationLedgerFile:
    """The ``.generation.json`` file of the specifications folder: read and written by this class only.

    Attributes:
        NAME (ClassVar[str]): The name of the file.
        logger (Logger): The logger of the file.
    """

    NAME: ClassVar[str] = ".generation.json"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader and writer of the ledger.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self, specs_dir: Path) -> Path:
        """Give the path of the ledger.

        Args:
            specs_dir (Path): The specifications folder.

        Returns:
            Path: The file of the ledger in that folder.
        """
        return specs_dir / self.NAME

    def read(self, specs_dir: Path, record: str) -> GenerationLedger:
        """Read the ledger, or start an empty one.

        Args:
            specs_dir (Path): The specifications folder.
            record (str): The path of the record, for an empty ledger.

        Returns:
            GenerationLedger: The ledger of the file, or an empty one when there is no file.

        Raises:
            SESpecGenerationLedgerUnreadable: If the file is not UTF-8 JSON or is not a ledger.
        """
        path = self.path(specs_dir)
        if not path.is_file():
            self.logger.debug("There is no ledger at %s.", path)
            return GenerationLedger(record=record, entries=[])
        try:
            ledger = GenerationLedger.model_validate(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, UnicodeDecodeError, ValueError, SEInvalidModelException, ValidationError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SESpecGenerationLedgerUnreadable(
                f"Cannot read the generation ledger {path} ({type(error).__name__}).",
                "Fix the file, or delete it to generate every page again, then run the command again.",
            ) from error
        self.logger.info("Read %s.", path)
        return ledger

    def write(self, specs_dir: Path, ledger: GenerationLedger) -> bool:
        """Write the ledger, atomically, unless the file already holds it.

        Args:
            specs_dir (Path): The specifications folder.
            ledger (GenerationLedger): The ledger.

        Returns:
            bool: ``True`` when the file was written, ``False`` when it already held these bytes.

        Raises:
            SESpecGenerationLedgerUnwritable: If the file cannot be written.
        """
        path = self.path(specs_dir)
        data = (json.dumps(ledger.model_dump(mode="json", by_alias=True), indent=2) + "\n").encode("utf-8")
        temporary: Optional[str] = None
        try:
            if path.is_file() and path.read_bytes() == data:
                self.logger.debug("The ledger %s is unchanged.", path)
                return False
            descriptor, temporary = tempfile.mkstemp(dir=specs_dir, prefix=f"{path.name}.", suffix=".tmp")
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(data)
            os.replace(temporary, path)
        except OSError as error:
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            if temporary is not None:
                Path(temporary).unlink(missing_ok=True)
            raise SESpecGenerationLedgerUnwritable(
                f"Cannot write the generation ledger {path}.",
                "Check that the folder exists and that you may write to it.",
            ) from error
        self.logger.info("Wrote %s.", path)
        return True
