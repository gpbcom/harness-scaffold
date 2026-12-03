from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.verification.models.exceptions import SEVerificationError


class FindingBuilder:
    """The findings of a verification: from failed checks, open signals and the code reviewer's file (UC-F25-34).

    Attributes:
        CORRECTIONS (Dict[str, str]): The correction asked for each kind of signal.
        logger (Logger): Logger instance.
    """

    CORRECTIONS: ClassVar[Dict[str, str]] = {
        "no_full_flow": "Add and run a Playwright test of the full flow against the real images.",
        "mocks_only": "Replace the stubbed Playwright specs with a test of the full flow against the real images.",
        "criteria_not_covered": "Run the check that covers the criterion, so that the suite covers it.",
    }

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fail(self, message: str) -> SEVerificationError:
        """Build a refusal, to be logged and raised.

        Args:
            message (str): The reason.

        Returns:
            SEVerificationError: The error.
        """
        return SEVerificationError(message)

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_findings(self, results: List[JsonTypes.Object], first: int) -> List[JsonTypes.Object]:
        """Return one finding for each failed check, numbered from a first number.

        Args:
            results (List[JsonTypes.Object]): The results of the checks.
            first (int): The number of the first finding.

        Returns:
            List[JsonTypes.Object]: The findings.
        """
        findings: List[JsonTypes.Object] = []
        for result in results:
            if result["status"] == "failed":
                findings.append(
                    {
                        "id": f"F{first + len(findings)}",
                        "source": "check",
                        "file": result["evidence"],
                        "line": 1,
                        "consequence": (
                            f"The check {result['name']!r} failed: the command {result['command']!r} "
                            f"exited with code {result['exit_code']}."
                        ),
                        "correction": "Change the code so that the check passes.",
                    }
                )
        self.logger.debug("Made %d findings of failed checks.", len(findings))
        return findings

    def signal_findings(self, signals: List[JsonTypes.Object], first: int) -> List[JsonTypes.Object]:
        """Return one finding for each open false-confidence signal, numbered from a first number.

        Args:
            signals (List[JsonTypes.Object]): The open signals.
            first (int): The number of the first finding.

        Returns:
            List[JsonTypes.Object]: The findings.
        """
        findings: List[JsonTypes.Object] = []
        for signal in signals:
            files = signal.get("files")
            named = files[0] if isinstance(files, list) and files else "the contract"
            kind = str(signal.get("kind"))
            findings.append(
                {
                    "id": f"F{first + len(findings)}",
                    "source": "signal",
                    "file": named,
                    "line": 1,
                    "consequence": str(signal.get("detail")),
                    "correction": self.CORRECTIONS.get(kind, "Remove the cause of the signal."),
                }
            )
        self.logger.debug("Made %d findings of open signals.", len(findings))
        return findings

    def read_findings(self, path: Optional[str], inline: Optional[str] = None) -> List[JsonTypes.Object]:
        """Read the reviewer's findings, from a file or inline, refusing any that is incomplete.

        Args:
            path (Optional[str]): The findings file.
            inline (Optional[str]): The findings as JSON text.

        Returns:
            List[JsonTypes.Object]: The findings.

        Raises:
            SEVerificationError: When the findings are missing, unreadable or incomplete.
        """
        if path and inline:
            refusal = self._fail("Give the findings with --findings or with --findings-json, not both.")
            self.logger.error("%s", refusal)
            raise refusal
        if not path and not inline:
            refusal = self._fail(
                "CHANGES_REQUESTED needs the findings of the code reviewer, with --findings or --findings-json."
            )
            self.logger.error("%s", refusal)
            raise refusal
        try:
            text = inline if inline else Path(str(path)).read_text(encoding="utf-8")
            data = json.loads(text)
        except (OSError, json.JSONDecodeError) as error:
            refusal = self._fail(f"The findings cannot be read: {type(error).__name__}.")
            self.logger.error("%s", refusal)
            raise refusal from error
        if not isinstance(data, list) or not data:
            refusal = self._fail("CHANGES_REQUESTED needs at least one finding.")
            self.logger.error("%s", refusal)
            raise refusal
        found: List[JsonTypes.Object] = []
        for index, item in enumerate(data, start=1):
            if not isinstance(item, dict):
                refusal = self._fail(f"The finding {index} is not an object.")
                self.logger.error("%s", refusal)
                raise refusal
            line = item.get("line")
            texts = {key: item.get(key) for key in ("file", "consequence", "correction")}
            if (
                isinstance(line, bool)
                or not isinstance(line, int)
                or line < 1
                or not all(isinstance(text, str) and text.strip() for text in texts.values())
            ):
                refusal = self._fail(
                    f"The finding {index} is incomplete. "  # noqa: E501
                    "It needs a file, a line from 1, a consequence and a correction."
                )
                self.logger.error("%s", refusal)
                raise refusal
            found.append({"id": f"F{index}", "source": "review", "line": line, **texts})
        return found
