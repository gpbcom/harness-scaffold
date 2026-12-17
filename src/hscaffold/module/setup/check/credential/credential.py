from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.check.credential.token.token import TokenCheck
from hscaffold.module.setup.init.replay.exception import SESetupReplayCredentialError


class CredentialScan:
    """Refuse a replayed harness.yaml whose values look like a credential (BR-F1-06).

    Attributes:
        tokens (TokenCheck): The check that judges whether a value looks like a token.
        logger (Logger): The logger of the scan.

    Notes:
        - **The value is never put in a message or a log**: the path only.
    """

    def __init__(self, tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None) -> None:
        """Create the scan.

        Args:
            tokens (Optional[TokenCheck]): The token check, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.tokens = tokens if tokens else TokenCheck()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _walk(self, value: JsonValue, prefix: str) -> Optional[str]:
        """Find the first string under a value that looks like a token.

        Args:
            value (JsonValue): A mapping, a list or a scalar of the dumped model.
            prefix (str): The dotted path of the value, empty at the root.

        Returns:
            Optional[str]: The dotted path of the first such string, or ``None``.
        """
        self.logger.debug("Scanning %r.", prefix)
        if isinstance(value, str):
            return prefix if self.tokens.looks_like_token(value) else None
        if isinstance(value, dict):
            for key, item in value.items():
                found = self._walk(item, f"{prefix}.{key}" if prefix else str(key))
                if found:
                    return found
        elif isinstance(value, list):
            for index, item in enumerate(value):
                found = self._walk(item, f"{prefix}[{index}]")
                if found:
                    return found
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def find_credential(self, config: HarnessConfig) -> Optional[str]:
        """Find the first value of the configuration that looks like a credential.

        Args:
            config (HarnessConfig): The configuration read from harness.yaml.

        Returns:
            Optional[str]: The dotted path of the first such value, or ``None``.
        """
        data = config.model_dump(mode="json", by_alias=True, exclude_none=True)
        path = self._walk(data, "")
        self.logger.debug("The scan %s a credential.", "found" if path else "found no")
        return path

    def scan_config(self, config: HarnessConfig) -> None:
        """Refuse a configuration that holds a credential.

        Args:
            config (HarnessConfig): The configuration read from harness.yaml.

        Raises:
            SESetupReplayCredentialError: If a value looks like a credential.
        """
        path = self.find_credential(config)
        if path:
            self.logger.error("Refused the credential found at %s.", path)
            raise SESetupReplayCredentialError(
                f"Invalid {path}: harness.yaml never holds a credential.",
                "Remove the value and keep the credential in the keyring or in an environment variable.",
            )
        self.logger.info("No value of the configuration looks like a credential.")
