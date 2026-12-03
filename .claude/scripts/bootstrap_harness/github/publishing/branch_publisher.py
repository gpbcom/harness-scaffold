from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.github.publishing.models.exceptions import SEPublishingError
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.tree.finish.ticket_publisher import TicketPublisher
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes


class BranchPublisher:
    """The push of a branch of the person's work and its pull request, labelled ``automerge`` (TKT-28).

    Attributes:
        REFUSED (Tuple[str, ...]): The branches that change only through pull requests.
        PREFIXES (Tuple[str, ...]): The GitFlow prefixes of the person's own branches.
        LABEL_COLOUR (str): The colour of the ``automerge`` label when it is created.
        LABEL_DESCRIPTION (str): The description of the ``automerge`` label when it is created.
        git (TicketGit): Runs git.
        tool (TicketPublisher): Runs ``gh``.
        logger (Logger): Logger instance.

    Notes:
        - **``develop``, ``master``, ``main`` and ``feature/tickets`` are refused**: the tickets' commits are
          published by ``ticket_tree.py finish`` only (TKT-5).
        - An open pull request of the branch is updated: it gets the label if it lacks it, and no second one is
          opened.
        - A pull request of a ``hotfix/`` branch goes to ``master``, any other to ``develop`` (TKT-15).
    """

    REFUSED: ClassVar[Tuple[str, ...]] = ("develop", "master", "main")
    PREFIXES: ClassVar[Tuple[str, ...]] = ("feature/", "bugfix/", "hotfix/")
    LABEL_COLOUR: ClassVar[str] = "0e8a16"
    LABEL_DESCRIPTION: ClassVar[str] = "Merged into develop once CI passes"

    def __init__(
        self, git: Optional[TicketGit] = None, tool: Optional[TicketPublisher] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the publisher.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            tool (Optional[TicketPublisher]): Runs ``gh``. Defaults to one on ``git``.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.tool = tool if tool else TicketPublisher([], self.git)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _open_pull_request(self, home: Path, branch: str, title: str, body: str) -> str:
        """Open the pull request of ``branch`` with the automerge label, or label the open one.

        Args:
            home (Path): The checkout of the branch.
            branch (str): The branch pushed.
            title (str): The title of a new pull request.
            body (str): The body of a new pull request.

        Returns:
            str: The address of the pull request.

        Raises:
            SEPublishingError: When the pull request cannot be labelled or opened.
        """
        self.tool.run_tool(
            home,
            "gh",
            "label",
            "create",
            TicketPublisher.AUTOMERGE_LABEL,
            "--color",
            self.LABEL_COLOUR,
            "--force",
            "--description",
            self.LABEL_DESCRIPTION,
        )
        code, listed = self.tool.run_tool(
            home, "gh", "pr", "list", "--head", branch, "--state", "open", "--json", "number,url"
        )
        try:
            found = json.loads(listed) if code == 0 and listed else []
        except json.JSONDecodeError:
            self.logger.debug("gh listed the pull requests of %s in a form that is not JSON.", branch)
            found = []
        if isinstance(found, list) and found and isinstance(found[0], dict):
            number, url = found[0].get("number"), str(found[0].get("url") or "")
            code, output = self.tool.run_tool(
                home,
                "gh",
                "api",
                "-X",
                "POST",
                f"{TicketPublisher.ISSUES_API}/{number}/labels",
                "-f",
                f"labels[]={TicketPublisher.AUTOMERGE_LABEL}",
            )
            if code != 0:
                self.logger.error("Labelling the pull request %s failed.", number)
                raise SEPublishingError(f"The branch is pushed but its pull request could not be labelled: {output}")
            self.logger.info("Labelled the open pull request %s of %s.", number, branch)
            return url
        args: List[str] = [
            "pr",
            "create",
            "--base",
            self.base_of(branch),
            "--head",
            branch,
            "--title",
            title,
            "--body",
            body,
        ]
        code, url = self.tool.run_tool(home, "gh", *args, "--label", TicketPublisher.AUTOMERGE_LABEL)
        if code != 0:
            self.logger.error("Opening the pull request of %s failed.", branch)
            raise SEPublishingError(f"The branch is pushed but the pull request could not be opened: {url}")
        self.logger.info("Opened the pull request of %s.", branch)
        return url.splitlines()[-1]

    ############################
    # Publicly Exposed Methods #
    ############################

    def base_of(self, branch: str) -> str:
        """Return the branch a pull request of ``branch`` goes to under GitFlow (TKT-15).

        Args:
            branch (str): The branch.

        Returns:
            str: ``master`` for a hotfix, ``develop`` for any other branch.
        """
        return "master" if branch.startswith("hotfix/") else TicketGit.DEVELOP

    def refusal(self, branch: str) -> Optional[str]:
        """Say why ``branch`` cannot be published here.

        Args:
            branch (str): The branch.

        Returns:
            Optional[str]: The reason, or ``None`` when the branch may be published.
        """
        self.logger.debug("Checking whether %s may be published.", branch)
        if branch in self.REFUSED:
            return f"{branch} changes only through pull requests (TKT-15)."
        if branch == TicketHomes.SHARED_BRANCH:
            return f"{TicketHomes.SHARED_BRANCH} is published by `ticket_tree.py finish` only (TKT-5)."
        if not branch.startswith(self.PREFIXES):
            return f"{branch} is not a GitFlow branch of the person's work ({', '.join(self.PREFIXES)})."
        return None

    def publish(self, home: Path, title: str, body: str) -> JsonTypes.Object:
        """Push the branch checked out in ``home`` and open or label its pull request (TKT-28).

        Args:
            home (Path): The checkout of the branch.
            title (str): The title of a new pull request.
            body (str): The body of a new pull request.

        Returns:
            JsonTypes.Object: ``pushed``, ``branch``, ``base`` and ``pull_request``.

        Raises:
            SEPublishingError: When the branch is refused, or its push or its pull request fails.
        """
        branch = self.git.current_branch(home)
        reason = self.refusal(branch)
        if reason:
            self.logger.error("%s is refused: %s", branch, reason)
            raise SEPublishingError(reason)
        code, output = self.git.command(
            home, "push", "--quiet", "--set-upstream", TicketGit.REMOTE, branch, check=False
        )
        if code != 0:
            self.logger.error("git push %s %s failed.", TicketGit.REMOTE, branch)
            raise SEPublishingError(f"git push {TicketGit.REMOTE} {branch} failed: {output}")
        url = self._open_pull_request(home, branch, title, body)
        self.logger.info("Published %s to %s.", branch, self.base_of(branch))
        return {"pushed": True, "branch": branch, "base": self.base_of(branch), "pull_request": url}
