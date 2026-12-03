from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.models.check_base import CheckBase


class DevelopBase:
    """The ``develop`` a ticket's own changes are checked onto: ``origin/develop``, fetched, as CI merges them (TKT-6).

    Attributes:
        REMOTE (str): The remote the pull requests go to.
        DEVELOP (str): The branch the pull requests go to.
        runner (CheckCommands): Runs git.
        logger (Logger): Logger instance.

    Notes:
        - The shared branch cannot follow ``develop`` while it holds ticket commits whose pull request is open
          (``follow-develop``, TKT-16), so a rule merged on ``develop`` meanwhile reached only CI, which builds the
          merge with ``develop``, after the push (T1.15 and T1.17, 2026-11-28). The checks judge that merge instead.
        - Without a remote, a fetch and a ref, or a merge base (a shallow checkout), the checks fall back to the shared
          branch's commit, and ``reason`` says so in the verdict (TKT-24). A failed fetch with a known
          ``origin/develop`` checks onto the one known.
    """

    REMOTE: ClassVar[str] = "origin"
    DEVELOP: ClassVar[str] = "develop"

    def __init__(self, runner: Optional[CheckCommands] = None, logger: Optional[Logger] = None) -> None:
        """Create the base.

        Args:
            runner (Optional[CheckCommands]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.runner = runner if runner else CheckCommands()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fallback(self, head: str, why: str) -> CheckBase:
        """Return the base of checks that run on the shared branch's commit alone, with the reason.

        Args:
            head (str): The shared branch's commit.
            why (str): Why ``origin/develop`` cannot be checked onto.

        Returns:
            CheckBase: The base, with no ``develop``.
        """
        self.logger.info("Checking on HEAD alone: %s.", why)
        reason = (
            f"{why}: checked on the shared branch's commit {head[:12]}, "
            f"not onto {self.REMOTE}/{self.DEVELOP} as CI will check it"
        )
        return CheckBase(head=head, develop="", merge_base="", reason=reason)

    ############################
    # Publicly Exposed Methods #
    ############################

    def resolve(self, root: Optional[Path] = None) -> CheckBase:
        """Fetch ``origin/develop`` and return the commits the ticket's own changes are checked on.

        Args:
            root (Optional[Path]): The checkout, ``ROOT`` by default.

        Returns:
            CheckBase: ``HEAD``, ``origin/develop`` and their merge base, or ``HEAD`` alone with the reason.
        """
        where = root if root is not None else CheckRepository.ROOT
        _, head = self.runner.run(["git", "rev-parse", "HEAD"], where)
        head = head.strip()
        if self.runner.run(["git", "remote", "get-url", self.REMOTE], where)[0] != 0:
            return self._fallback(head, f"no remote {self.REMOTE}")
        remote_ref = f"refs/remotes/{self.REMOTE}/{self.DEVELOP}"
        fetched, _ = self.runner.run(
            ["git", "fetch", "--quiet", self.REMOTE, f"+refs/heads/{self.DEVELOP}:{remote_ref}"],
            where,
            {"GIT_TERMINAL_PROMPT": "0"},
        )
        if fetched != 0:
            self.logger.warning("git could not fetch %s/%s: checking onto the one known.", self.REMOTE, self.DEVELOP)
        code, develop = self.runner.run(["git", "rev-parse", "--verify", "--quiet", f"{remote_ref}^{{commit}}"], where)
        if code != 0 or not develop.strip():
            return self._fallback(head, f"no {self.REMOTE}/{self.DEVELOP} could be fetched")
        code, merge_base = self.runner.run(["git", "merge-base", head, develop.strip()], where)
        if code != 0 or not merge_base.strip():
            return self._fallback(head, f"no merge base of HEAD and {self.REMOTE}/{self.DEVELOP}")
        base = CheckBase(head=head, develop=develop.strip(), merge_base=merge_base.strip(), reason="")
        self.logger.debug("Checking onto %s/%s %s.", self.REMOTE, self.DEVELOP, base.develop[:12])
        return base
