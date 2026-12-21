from __future__ import annotations

# Standard library imports
import hashlib
import json
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.model.module.qa.runner.run.input.input import RunInput


class RunKey:
    """The key of a run: the hash of its inputs, so that one set of inputs is one run.

    Attributes:
        LENGTH (ClassVar[int]): The number of hexadecimal characters of a key.
        logger (Logger): The logger of the key.
    """

    LENGTH: ClassVar[int] = 12

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the key computer.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def compute(self, run_input: RunInput) -> str:
        """Compute the key of the inputs of a run.

        Args:
            run_input (RunInput): The inputs of the run.

        Returns:
            str: The first ``LENGTH`` hexadecimal characters of the SHA-256 of the inputs, as sorted compact JSON.
        """
        payload = json.dumps(run_input.model_dump(mode="json", by_alias=True), sort_keys=True, separators=(",", ":"))
        key = hashlib.sha256(payload.encode("utf-8")).hexdigest()[: self.LENGTH]
        self.logger.debug("Computed the run key %s.", key)
        return key

    def run_id(self, run_input: RunInput, attempt: int) -> str:
        """Build the ID of one attempt of a run.

        Args:
            run_input (RunInput): The inputs of the run.
            attempt (int): The number of the attempt.

        Returns:
            str: ``<release>-<run-key>-a<attempt>``.
        """
        return f"{run_input.release}-{self.compute(run_input)}-a{attempt}"
