from __future__ import annotations

# Standard library imports
import json
import re
import subprocess
import time
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Pattern

# First-party imports
from bootstrap_harness.github.board.board_config import BoardConfig
from bootstrap_harness.github.board.board_printer import BoardPrinter
from bootstrap_harness.models.json_types import JsonTypes


class GithubClient:
    """Every call the board makes to GitHub, through ``gh``: its JSON answer, retried when GitHub throttles.

    Attributes:
        ATTEMPTS (int): How many times a throttled call is tried.
        THROTTLED (Pattern[str]): What GitHub answers when it throttles.
        config (BoardConfig): Where the board lives.
        printer (BoardPrinter): Where the waits are told.
        logger (Logger): Logger instance.

    Notes:
        - **GitHub throttles content creation**: a call answered with a rate limit waits and tries again, up to
          ``ATTEMPTS`` times, then stops with a message that says the same command resumes.
        - With ``tolerate_existing``, a link GitHub already holds (made just before a stop, not yet recorded) counts as
          made, so that a resumed bootstrap goes on (TKT-23).
    """

    ATTEMPTS: ClassVar[int] = 12
    THROTTLED: ClassVar[Pattern[str]] = re.compile(
        r"rate limit|abuse|was submitted too quickly|HTTP 403|HTTP 429|HTTP 502|timeout", re.IGNORECASE
    )

    def __init__(
        self,
        config: Optional[BoardConfig] = None,
        printer: Optional[BoardPrinter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the client.

        Args:
            config (Optional[BoardConfig]): Where the board lives. Defaults to the environment's repository.
            printer (Optional[BoardPrinter]): Where the waits are told.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.config = config if config else BoardConfig()
        self.printer = printer if printer else BoardPrinter()

    ############################
    # Publicly Exposed Methods #
    ############################

    def gh(self, args: List[str], payload: JsonTypes.Value = None, tolerate_existing: bool = False) -> JsonTypes.Value:
        """Run ``gh`` and return its JSON output, waiting and retrying when GitHub throttles.

        Args:
            args (List[str]): The arguments of ``gh``.
            payload (JsonTypes.Value): The JSON sent on stdin, or None for none.
            tolerate_existing (bool): Whether an answer saying the link already exists counts as done.

        Returns:
            JsonTypes.Value: The decoded answer, or None when it is empty or tolerated.

        Raises:
            SystemExit: When ``gh`` fails for another reason, or GitHub keeps throttling.
        """
        for attempt in range(self.ATTEMPTS):
            result = subprocess.run(
                ["gh", *args],
                input=json.dumps(payload) if payload is not None else None,
                capture_output=True,
                text=True,
                check=False,
            )
            if result.returncode == 0:
                return json.loads(result.stdout) if result.stdout.strip() else None
            error = result.stderr + result.stdout
            if tolerate_existing and self.config.ALREADY_LINKED.search(error):
                self.logger.debug("GitHub already holds this link.")
                return None
            if self.THROTTLED.search(error):
                wait = min(60 * (attempt + 1), 600)
                self.logger.info("GitHub throttles, waiting %d s.", wait)
                self.printer.out(f"   ⏳ GitHub throttles ({error.strip().splitlines()[-1][:80]}), waiting {wait} s")
                time.sleep(wait)
                continue
            self.logger.error("gh %s failed.", " ".join(args[:3]))
            raise SystemExit(f"gh {' '.join(args[:3])} failed: {error.strip()}")
        self.logger.error("GitHub kept throttling.")
        raise SystemExit("GitHub kept throttling: run the same command again later, it resumes.")

    def gql(self, query: str, tolerate_existing: bool = False, **variables: JsonTypes.Value) -> JsonTypes.Object:
        """Run one GraphQL query or mutation through ``gh`` and return its ``data``.

        Args:
            query (str): The GraphQL document.
            tolerate_existing (bool): Whether an answer saying the link already exists counts as done.
            **variables (JsonTypes.Value): The variables of the document.

        Returns:
            JsonTypes.Object: The ``data`` of the answer, empty when an existing link was tolerated.

        Raises:
            SystemExit: When GitHub answers with GraphQL errors.
        """
        data = self.gh(["api", "graphql", "--input", "-"], {"query": query, "variables": variables}, tolerate_existing)
        if data is None and tolerate_existing:
            return {}
        assert isinstance(data, dict)
        if data.get("errors"):
            self.logger.error("GitHub answered with GraphQL errors.")
            raise SystemExit(f"GraphQL error: {data['errors']}")
        answer: JsonTypes.Object = data["data"]
        return answer

    def rest(
        self, method: str, path: str, payload: JsonTypes.Value = None, tolerate_existing: bool = False
    ) -> JsonTypes.Value:
        """Call one REST endpoint of GitHub through ``gh`` and return its answer.

        Args:
            method (str): The HTTP method.
            path (str): The endpoint, relative to the API root.
            payload (JsonTypes.Value): The JSON body, sent on stdin, or None for no body.
            tolerate_existing (bool): Whether an answer saying the item already exists counts as done.

        Returns:
            JsonTypes.Value: The decoded answer, or None when it is empty or tolerated.
        """
        args = ["api", "-X", method, path, "--input", "-"] if payload is not None else ["api", "-X", method, path]
        self.logger.debug("Calling %s %s.", method, path)
        return self.gh(args, payload, tolerate_existing)
