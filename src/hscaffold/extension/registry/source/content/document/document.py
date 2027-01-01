from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Type, TypeVar

# Third-party imports
import yaml
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.extension.registry.source.exception import SEPackSourceContentError
from hscaffold.model.extension.registry.source.hook.hook import PackHooks
from hscaffold.model.extension.registry.source.server.server import PackServers

DocumentT = TypeVar("DocumentT", PackHooks, PackServers)


class PackDocumentFile:
    """A YAML file of a pack, read with ``yaml.safe_load`` into its model, so that no code of a pack runs (D43).

    Attributes:
        logger (Logger): The logger of the class.

    Notes:
        - The model names the file it is read from, in its ``FILE_NAME``.
        - **No content of a file is ever logged**, only paths, field names and type names.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def load(self, folder: Path, model: Type[DocumentT]) -> DocumentT:
        """Read and validate one file of a pack.

        Args:
            folder (Path): The folder of the pack.
            model (Type[DocumentT]): The model of the file.

        Returns:
            DocumentT: The validated content of the file.

        Raises:
            SEPackSourceContentError: When the file is missing, unreadable, not YAML, not a mapping or invalid.
        """
        path = folder / model.FILE_NAME
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, ValueError, yaml.YAMLError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEPackSourceContentError(
                f"Cannot read {model.FILE_NAME} at {path}.",
                "Add it to the pack as a YAML file in UTF-8, then tag a new version.",
            ) from error
        if not isinstance(data, dict):
            self.logger.error("The pack file %s is not a mapping.", path)
            raise SEPackSourceContentError(
                f"{model.FILE_NAME} at {path} is not a mapping.",
                "Write its entries as a list under its key, then tag a new version.",
            )
        try:
            document = model.model_validate(data)
        except SEInvalidModelException as error:
            self.logger.error("Invalid pack file %s: %s.", path, type(error).__name__)
            raise SEPackSourceContentError(
                f"Invalid {model.FILE_NAME} at {path}: {error.cause}",
                f"Fix the field named in {model.FILE_NAME}, then tag a new version.",
            ) from error
        except ValidationError as error:
            location = ".".join(str(part) for part in error.errors()[0]["loc"]) or model.FILE_NAME
            self.logger.error("Invalid pack file %s at %s.", path, location)
            raise SEPackSourceContentError(
                f"Invalid {model.FILE_NAME} at {path}, at {location}.",
                f"Fix the field named in {model.FILE_NAME}, then tag a new version.",
            ) from error
        self.logger.info("Read the pack file %s.", path)
        return document
