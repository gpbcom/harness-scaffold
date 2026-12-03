from __future__ import annotations

# Standard library imports
import json
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.efficiency.parsing.progress_text import ProgressText


class GithubReader:
    """What GitHub holds about a pull request, read through ``gh`` and never required (TKT-24).

    Attributes:
        progress (ProgressText): Reads the dates.
        logger (Logger): Logger instance.
    """

    DEFAULT_REPO_FILE: ClassVar[Path] = Path(".claude/harness.json")
    NEEDS_PERSON: ClassVar[str] = "needs-person"

    def __init__(self, progress: Optional[ProgressText] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            progress (Optional[ProgressText]): Reads the dates. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.progress = progress if progress else ProgressText()

    ############################
    # Publicly Exposed Methods #
    ############################

    def repository_name(self, root: Path) -> str:
        """Return the GitHub repository named by ``.claude/harness.json`` of a checkout.

        Args:
            root (Path): The checkout.

        Returns:
            str: The ``repo`` of the file, empty when the file is missing or unreadable.
        """
        self.logger.debug("Returning the GitHub repository named by ``.claude/harness.json`` of a checkout.")
        path = root / self.DEFAULT_REPO_FILE
        try:
            return str(json.loads(path.read_text(encoding="utf-8")).get("repo", "")) if path.is_file() else ""
        except (OSError, json.JSONDecodeError):
            return ""

    def gh(self, root: Path, *args: str) -> Optional[str]:
        """Run ``gh`` and return its output, or None when it is missing, offline or refused (TKT-24).

        Args:
            root (Path): The root.
            args (str): The args.

        Returns:
            Optional[str]: Run ``gh`` and return its output, or None when it is missing, offline or refused (TKT-24).
        """
        self.logger.debug(
            "Running ``gh`` and return its output, or None when it is missing, offline or refused (TKT-24)."
        )
        try:
            result = subprocess.run(["gh", *args], cwd=root, capture_output=True, text=True, check=False, timeout=60)
        except (OSError, subprocess.TimeoutExpired):
            return None
        return result.stdout if result.returncode == 0 else None

    def pull_request(self, root: Path, repo: str, number: int, with_checks: bool) -> Optional[JsonTypes.Object]:
        """Return a pull request's open-to-merge minutes and, when asked, the check runs of each of its commits.

        Args:
            root (Path): The root.
            repo (str): The repo.
            number (int): The number.
            with_checks (bool): The with checks.

        Returns:
            Optional[JsonTypes.Object]: Pull request's open-to-merge minutes and, when asked, the check runs of each of its commits.
        """  # noqa: E501
        self.logger.debug(
            "Returning a pull request's open-to-merge minutes and, when asked, the check runs of each of its commits."
        )
        shown = self.gh(root, "pr", "view", str(number), "-R", repo, "--json", "createdAt,mergedAt,commits,labels")
        if shown is None:
            return None
        data = json.loads(shown)
        opened, merged_at = (
            self.progress.local(str(data.get("createdAt") or "")),
            self.progress.local(str(data.get("mergedAt") or "")),
        )
        facts: JsonTypes.Object = {
            "open_to_merge_min": self.progress.minutes_between(opened, merged_at),
            "commits": len(data.get("commits") or []),
            "needs_person": any(label.get("name") == self.NEEDS_PERSON for label in data.get("labels") or []),
        }
        if not with_checks:
            return facts
        tally: Dict[str, int] = {}
        failing: List[str] = []
        for commit in data.get("commits") or []:
            listed = self.gh(
                root,
                "api",
                f"repos/{repo}/commits/{commit.get('oid')}/check-runs?per_page=100",
                "--jq",
                '.check_runs[] | [.name, (.conclusion // "pending")] | @tsv',
            )
            if listed is None:
                return facts
            for line in listed.splitlines():
                name, _, conclusion = line.partition("\t")
                tally[conclusion] = tally.get(conclusion, 0) + 1
                if conclusion in ("failure", "timed_out", "cancelled"):
                    failing.append(name)
        facts["checks"] = tally  # type: ignore
        facts["failing"] = sorted(set(failing))  # type: ignore
        return facts
