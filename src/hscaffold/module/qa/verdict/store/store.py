from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.verdict.exception import SEVerdictUnwritable


class VerdictStore:
    """The verdict file of a run, ``<run folder>/verdicts.json`` (E-F8-03, UC-F8-04).

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the verdict file.
        logger (Logger): The logger of the store.

    Notes:
        - The same verdict gives the same bytes on every system (BR-F8-02), written in binary so the line ends stay LF.
    """

    FILE_NAME: ClassVar[str] = "verdicts.json"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the store.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def dump(self, verdict: RunVerdict) -> bytes:
        """Serialise a verdict to its stable bytes.

        Args:
            verdict (RunVerdict): The verdict.

        Returns:
            bytes: The JSON with sorted keys, UTF-8, LF line ends and a final newline.
        """
        document = verdict.model_dump(mode="json", by_alias=True, exclude_none=True)
        text = json.dumps(document, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
        self.logger.debug("Dumped the verdict of the run %s.", verdict.run_id)
        return text.encode("utf-8")

    def read(self, folder: Path) -> Optional[RunVerdict]:
        """Read the verdict file back.

        Args:
            folder (Path): The run folder.

        Returns:
            Optional[RunVerdict]: The verdict, or ``None`` when the file is missing, cannot be read or is refused.
        """
        try:
            verdict = RunVerdict.model_validate_json((folder / self.FILE_NAME).read_text(encoding="utf-8"))
        except FileNotFoundError:
            self.logger.debug("There is no verdict file to read.")
            return None
        except (OSError, UnicodeDecodeError, ValidationError, SEInvalidModelException) as error:
            self.logger.warning("The verdict file cannot be read: %s.", type(error).__name__)
            return None
        self.logger.info("Read the verdict of the run %s.", verdict.run_id)
        return verdict

    def write(self, folder: Path, verdict: RunVerdict) -> Path:
        """Write the verdict file, leaving a file with the same bytes untouched.

        Args:
            folder (Path): The run folder.
            verdict (RunVerdict): The verdict.

        Returns:
            Path: The path of the file.

        Raises:
            SEVerdictUnwritable: If the file cannot be written.
        """
        path = folder / self.FILE_NAME
        data = self.dump(verdict)
        try:
            if path.is_file() and path.read_bytes() == data:
                self.logger.debug("The verdict of the run %s is unchanged.", verdict.run_id)
                return path
            folder.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        except OSError as error:
            self.logger.error("The verdict of the run %s cannot be written: %s.", verdict.run_id, type(error).__name__)
            raise SEVerdictUnwritable(
                f"Cannot write the verdict of the run {verdict.run_id} ({type(error).__name__}).",
                "Check that the run folder can be written, then run the command again.",
            ) from error
        self.logger.info("Wrote the verdict of the run %s.", verdict.run_id)
        return path
