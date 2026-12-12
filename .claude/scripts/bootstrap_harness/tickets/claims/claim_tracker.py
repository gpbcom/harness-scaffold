from __future__ import annotations

# Standard library imports
import json
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class ClaimTracker:
    """Reads the verified account and the assignees of a ticket's issue, and assigns it, through ``gh``.

    Attributes:
        GITHUB_STATE (Path): The issues and links of the board, from the main checkout.
        logger (Logger): Logger instance.

    Notes:
        - The account is the one ``gh`` is signed in with, **never** ``git config`` (REQ-T03-07, D44).
        - No method raises: a failure is logged at ``WARNING`` and given as none or false.
    """

    GITHUB_STATE: ClassVar[Path] = Path(".claude/github.json")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the tracker.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _state(self, main: Path) -> JsonTypes.Object:
        """Return the recorded state of the board, or an empty one when it cannot be read.

        Args:
            main (Path): The main checkout.

        Returns:
            JsonTypes.Object: The state.
        """
        path = main / self.GITHUB_STATE
        if not path.is_file():
            self.logger.debug("No %s in %s.", self.GITHUB_STATE, main)
            return {}
        try:
            state = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            self.logger.warning("Cannot read %s: %s.", path, type(error).__name__)
            return {}
        return state if isinstance(state, dict) else {}

    def _gh(self, main: Path, arguments: List[str]) -> Optional[str]:
        """Run ``gh`` and return its output, or none when it fails or is not installed.

        Args:
            main (Path): The main checkout, where ``gh`` runs.
            arguments (List[str]): The arguments after ``gh``.

        Returns:
            Optional[str]: The standard output, or none on a failure.
        """
        self.logger.debug("Running gh %s.", arguments[0])
        try:
            result = subprocess.run(
                ["gh", *arguments],
                capture_output=True,
                text=True,
                check=False,
                cwd=main,
            )
        except FileNotFoundError:
            self.logger.warning("The gh command is not installed.")
            return None
        if result.returncode != 0:
            self.logger.warning("gh %s failed (exit code %d).", arguments[0], result.returncode)
            return None
        return result.stdout

    ############################
    # Publicly Exposed Methods #
    ############################

    def repository(self, main: Path) -> Optional[str]:
        """Return the repository recorded in ``.claude/github.json``.

        Args:
            main (Path): The main checkout.

        Returns:
            Optional[str]: The ``owner/name``, or none when missing.
        """
        repo = self._state(main).get("repo")
        self.logger.debug("Repository: %s.", repo)
        return repo if isinstance(repo, str) else None

    def issue_of(self, main: Path, ticket: str) -> Optional[int]:
        """Return the number of a ticket's issue.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            Optional[int]: The issue number, or none when missing.
        """
        issues = self._state(main).get("issues")
        issue = issues.get(ticket) if isinstance(issues, dict) else None
        number = issue.get("number") if isinstance(issue, dict) else None
        self.logger.debug("Issue of %s: %s.", ticket, number)
        if isinstance(number, int) and not isinstance(number, bool):
            return number
        return None

    def verified_account(self, main: Path) -> Optional[str]:
        """Return the login ``gh`` is signed in with.

        Args:
            main (Path): The main checkout.

        Returns:
            Optional[str]: The login, or none when ``gh`` fails, is missing or prints nothing.
        """
        output = self._gh(main, ["api", "user", "--jq", ".login"])
        login = output.strip() if output is not None else ""
        if not login:
            self.logger.warning("GitHub gave no verified account.")
            return None
        self.logger.info("The verified account is %s.", login)
        return login

    def assignees(self, main: Path, repo: str, issue: int) -> Optional[Tuple[str, ...]]:
        """Return the logins assigned to an issue.

        Args:
            main (Path): The main checkout.
            repo (str): The repository, ``owner/name``.
            issue (int): The issue number.

        Returns:
            Optional[Tuple[str, ...]]: The logins in order, or none when ``gh`` fails or is missing.
        """
        output = self._gh(main, ["api", f"repos/{repo}/issues/{issue}", "--jq", ".assignees[].login"])
        if output is None:
            return None
        found = tuple(line.strip() for line in output.splitlines() if line.strip())
        self.logger.info("Issue #%d has %d assignees.", issue, len(found))
        return found

    def assign(self, main: Path, repo: str, issue: int, login: str) -> bool:
        """Assign an issue to a login.

        Args:
            main (Path): The main checkout.
            repo (str): The repository, ``owner/name``.
            issue (int): The issue number.
            login (str): The login to assign.

        Returns:
            bool: Whether GitHub accepted the assignment.
        """
        arguments = ["api", "-X", "POST", f"repos/{repo}/issues/{issue}/assignees", "-f", f"assignees[]={login}"]
        if self._gh(main, arguments) is None:
            return False
        self.logger.info("Issue #%d is assigned to %s.", issue, login)
        return True
