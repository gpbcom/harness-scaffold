from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# Third-party imports
import yaml
from pydantic import ValidationError

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceManifestError
from hscaffold.model.extension.registry.source.manifest.exception import SEInvalidPackManifestException
from hscaffold.model.extension.registry.source.manifest.manifest import PackManifest


class PackManifestFile:
    """The manifest ``hscaffold-pack.yaml`` of a pack checkout.

    Attributes:
        logger (Logger): The logger of the class.

    Notes:
        - **No value of the file is ever logged**, only paths and type names.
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

    def load(self, checkout: Path) -> PackManifest:
        """Read and validate the manifest of a checkout.

        Args:
            checkout (Path): The folder of the pack.

        Returns:
            PackManifest: The validated manifest.

        Raises:
            SEPackSourceManifestError: If the file is missing, unreadable, not YAML, not a mapping or invalid.
        """
        path = checkout / PackManifest.FILE_NAME
        if not path.exists():
            self.logger.error("The manifest %s does not exist.", path)
            raise SEPackSourceManifestError(
                f"The pack has no {PackManifest.FILE_NAME} at {path}.",
                f"Add a {PackManifest.FILE_NAME} with the kind, the name and the engine range of the pack.",
            )
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEPackSourceManifestError(
                f"Cannot read {PackManifest.FILE_NAME} at {path}.",
                "Check that it is a YAML file in UTF-8.",
            ) from error
        if not isinstance(data, dict):
            self.logger.error("The manifest %s is not a mapping.", path)
            raise SEPackSourceManifestError(
                f"{PackManifest.FILE_NAME} at {path} is not a mapping.",
                "Write the kind, the name and the engine range as keys.",
            )
        try:
            manifest = PackManifest.model_validate(data)
        except SEInvalidPackManifestException as error:
            self.logger.error("Invalid manifest %s: %s.", path, type(error).__name__)
            raise SEPackSourceManifestError(
                f"Invalid {PackManifest.FILE_NAME} at {path}: {error.cause}",
                "Fix the field named in the manifest of the pack.",
            ) from error
        except ValidationError as error:
            first = error.errors()[0]
            location = ".".join(str(part) for part in first["loc"]) or PackManifest.FILE_NAME
            self.logger.error("Invalid manifest %s at %s.", path, location)
            raise SEPackSourceManifestError(
                f"Invalid {PackManifest.FILE_NAME} at {path}, at {location}.",
                "Fix the field named in the manifest of the pack.",
            ) from error
        self.logger.info("Loaded the manifest %s.", path)
        return manifest
