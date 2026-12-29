from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.call.exception import SECallPolicyInvalid
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEException
from hscaffold.model.core.call.catalog.catalog import RetryPolicyCatalog
from hscaffold.model.core.call.policy.policy import RetryPolicy


class RetryPolicyFile:
    """The reader of the retry policies, the ``call-retry`` section of app.yaml.

    Attributes:
        SECTION (ClassVar[str]): The key of the section of app.yaml that holds the policies.
        path (Optional[Path]): The configuration file to read, the one shipped with the engine when ``None``.
        logger (Logger): The logger of the reader.
    """

    SECTION: ClassVar[str] = "call-retry"

    def __init__(self, path: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of the policies.

        Args:
            path (Optional[Path]): The ``app.yaml`` to read, the one shipped with the engine by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.path = path
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> RetryPolicyCatalog:
        """Read and validate the retry policies, as the file holds them now.

        Returns:
            RetryPolicyCatalog: The policy of each key.

        Raises:
            SECallPolicyInvalid: If the section is missing, unreadable or invalid.
        """
        app = AppConfigFile(self.path)
        try:
            catalog = RetryPolicyCatalog.model_validate({"policies": app.section(self.SECTION)})
        except SEException as error:
            self.logger.error("Invalid retry policies: %s.", type(error).__name__)
            raise SECallPolicyInvalid(error.cause, error.action) from error
        except ValidationError as error:
            self.logger.error("Invalid retry policies: %s.", type(error).__name__)
            raise SECallPolicyInvalid(
                f"Invalid {self.SECTION} section in {app.path}.",
                "Make it a mapping of keys to retry policies.",
            ) from error
        self.logger.debug("Read %d retry policies.", len(catalog.policies))
        return catalog

    def policy(self, key: str) -> RetryPolicy:
        """Give the retry policy of a key, or the default one of its family.

        Args:
            key (str): The key, such as ``agent.reviewer`` or ``http.github``.

        Returns:
            RetryPolicy: The entry of the key, else the entry ``<family>.default``.

        Raises:
            SECallPolicyInvalid: If the section is missing, unreadable or invalid, or the key is of no family.
        """
        self.logger.debug("Reading the retry policy %s.", key)
        catalog = self.read()
        try:
            return catalog.policy(key)
        except SEException as error:
            self.logger.error("No retry policy: %s.", type(error).__name__)
            raise SECallPolicyInvalid(error.cause, error.action) from error
