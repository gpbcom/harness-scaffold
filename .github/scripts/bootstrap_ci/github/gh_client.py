from __future__ import annotations

# Standard library imports
import os
import subprocess
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from bootstrap_ci.github.models.exceptions import SEGhCallFailed


class GhClient:
    """Run the ``gh`` command line, the way every CI script that talks to GitHub does.

    Attributes:
        logger (Logger): Logger instance.

    Notes:
        - A call never logs its arguments past the verb: they can hold a token or the text of an issue.
        - **``token`` replaces ``GH_TOKEN`` for one call only**, so that a script that holds two tokens (the
          repository's and the board's) never leaks one into the other's calls.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the client.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def run(self, args: List[str], token: Optional[str] = None) -> subprocess.CompletedProcess[str]:
        """Run ``gh`` and return the finished process, whatever its exit code.

        Args:
            args (List[str]): The arguments of ``gh``.
            token (Optional[str]): The value of ``GH_TOKEN`` for this call. The environment's own when ``None``.

        Returns:
            subprocess.CompletedProcess[str]: The finished process, with its output as text.
        """
        env = dict(os.environ)
        if token is not None:
            env["GH_TOKEN"] = token
        self.logger.debug("Running gh %s.", " ".join(args[:2]))
        return subprocess.run(["gh", *args], capture_output=True, text=True, check=False, env=env)

    def output(self, args: List[str], token: Optional[str] = None, words: int = 3) -> str:
        """Run ``gh`` and return its standard output.

        Args:
            args (List[str]): The arguments of ``gh``.
            token (Optional[str]): The value of ``GH_TOKEN`` for this call. The environment's own when ``None``.
            words (int): How many arguments the error message names.

        Returns:
            str: The standard output.

        Raises:
            SEGhCallFailed: ``gh`` exited with an error.

        Notes:
            The failure is logged at ``ERROR`` just before it is raised, with the arguments but never the token.
            Logs go to stderr, so stdout, which workflows parse, never changes.
        """
        result = self.run(args, token)
        if result.returncode != 0:
            self.logger.error("gh %s ended with exit code %d.", " ".join(args[:2]), result.returncode)
            raise SEGhCallFailed(f"gh {' '.join(args[:words])} failed: {result.stderr.strip()}")
        return result.stdout
