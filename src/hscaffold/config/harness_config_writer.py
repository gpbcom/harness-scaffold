from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.config.exceptions import SEHarnessFileUnwritable
from hscaffold.models.config.harness_config.exceptions import SEHarnessConfigCredential
from hscaffold.models.config.harness_section import HarnessSection


class HarnessConfigWriter:
    """Write a harness.yaml model to text or to its file, the only writer of the file.

    Attributes:
        logger (Logger): The logger of the writer.

    Notes:
        - **A credential is refused before anything is written**, and its value is never logged.
        - The text is the same bytes on every system: UTF-8, LF line ends, keys in the model's order.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the writer.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _find_credential(self, value: JsonValue, prefix: str) -> Optional[str]:
        """Find the first mapping key that names a credential.

        Args:
            value (JsonValue): A mapping, a list or a scalar of the dumped model.
            prefix (str): The dotted path of the value, empty at the root.

        Returns:
            Optional[str]: The dotted path of the first credential key, or ``None``.
        """
        self.logger.debug("Looking for a credential key under %r.", prefix)
        if isinstance(value, dict):
            for key, item in value.items():
                path = f"{prefix}.{key}" if prefix else str(key)
                if HarnessSection.is_credential(str(key)):
                    return path
                found = self._find_credential(item, path)
                if found:
                    return found
        elif isinstance(value, list):
            for index, item in enumerate(value):
                found = self._find_credential(item, f"{prefix}[{index}]")
                if found:
                    return found
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def dump(self, config: HarnessSection) -> str:
        """Render a model as YAML text.

        Args:
            config (HarnessSection): The model to render.

        Returns:
            str: The YAML text, keys in the model's order, ending with one line end.

        Raises:
            SEHarnessConfigCredential: If a key of the model names a credential.
        """
        self.logger.debug("Dumping %s to YAML.", type(config).__name__)
        data = config.model_dump(mode="json", exclude_none=True)
        path = self._find_credential(data, "")
        if path:
            self.logger.error("Refused to write the credential key %s of %s.", path, type(config).__name__)
            raise SEHarnessConfigCredential(
                f"Invalid {path}: harness.yaml never holds a credential.",
                "Keep the credential in the keyring and name its entry in a key ending '-key'.",
            )
        return yaml.safe_dump(data, allow_unicode=True, default_flow_style=False, sort_keys=False, width=4096)

    def write(self, config: HarnessSection, path: Path) -> None:
        """Write a model to harness.yaml.

        Args:
            config (HarnessSection): The model to write.
            path (Path): The file to write.

        Raises:
            SEHarnessConfigCredential: If a key of the model names a credential, and then nothing is written.
            SEHarnessFileUnwritable: If the file cannot be written.
        """
        text = self.dump(config)
        try:
            path.write_text(text, encoding="utf-8", newline="\n")
        except OSError as error:
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            raise SEHarnessFileUnwritable(
                f"Cannot write {path}.",
                "Check that the folder exists and that you may write to it.",
            ) from error
        self.logger.info("Wrote %s.", path)
