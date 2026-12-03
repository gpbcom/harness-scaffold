from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from typing import Callable, ClassVar, List, Optional, Set

# First-party imports
from bootstrap_ci.github.gh_client import GhClient
from bootstrap_ci.models.json_types import JsonTypes


class DoneCloser:
    """What a merged pull request finished on GitHub, closed through ``gh``.

    Attributes:
        CLOSING (re.Pattern[str]): A closing keyword followed by an issue of this repository, as GitHub reads them.
        PULL_REQUEST (str): The GraphQL query of a pull request's state, body and linked issues.
        ISSUE (str): The GraphQL query of an issue's state, milestone and parent.
        CHILDREN (str): The GraphQL query of an issue's state and the state of each of its sub-issues.
        repo (str): The repository, ``owner/name``.
        closed (List[int]): The issues closed by this run, in order.
        milestones_closed (List[int]): The milestones closed by this run, in order.
        emit (Callable[[str], None]): Where each line of the report goes, as it is made.
        gh (GhClient): The client of ``gh``.
        logger (Logger): Logger instance.
    """

    CLOSING: ClassVar[re.Pattern[str]] = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s*:?\s+#(\d+)\b")
    PULL_REQUEST: ClassVar[str] = (
        "query($owner:String!,$name:String!,$number:Int!){ repository(owner:$owner,name:$name){ "
        "pullRequest(number:$number){ merged body closingIssuesReferences(first:100){ nodes{ number } } } } }"
    )
    ISSUE: ClassVar[str] = (
        "query($owner:String!,$name:String!,$number:Int!){ repository(owner:$owner,name:$name){ "
        "issue(number:$number){ number state milestone{ number } parent{ number state } } } }"
    )
    CHILDREN: ClassVar[str] = (
        "query($owner:String!,$name:String!,$number:Int!){ repository(owner:$owner,name:$name){ "
        "issue(number:$number){ number state subIssues(first:100){ totalCount nodes{ number state } } } } }"
    )

    def __init__(
        self,
        repo: str,
        emit: Callable[[str], None],
        gh: Optional[GhClient] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Initialise the closer of one repository.

        Args:
            repo (str): The repository, ``owner/name``.
            emit (Callable[[str], None]): Where each line of the report goes.
            gh (Optional[GhClient]): The client of ``gh``. A new one by default.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.gh = gh if gh else GhClient()
        self.emit = emit
        self.repo = repo
        self.closed: List[int] = []
        self.milestones_closed: List[int] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _graphql(self, query: str, number: int) -> JsonTypes.Object:
        """Run one GraphQL query about an issue or a pull request of the repository.

        Args:
            query (str): The query, with the variables ``owner``, ``name`` and ``number``.
            number (int): The issue or the pull request.

        Returns:
            JsonTypes.Object: The ``repository`` of the answer.
        """
        self.logger.debug("Running a GraphQL query on #%d.", number)
        owner, name = self.repo.split("/", 1)
        out = self.gh.output(
            [
                "api",
                "graphql",
                "-f",
                f"query={query}",
                "-f",
                f"owner={owner}",
                "-f",
                f"name={name}",
                "-F",
                f"number={number}",
            ]
        )
        data = json.loads(out)["data"]["repository"]
        assert isinstance(data, dict)
        return data

    def _issue(self, number: int) -> JsonTypes.Object:
        """Read an issue's state, milestone and parent.

        Args:
            number (int): The issue.

        Returns:
            JsonTypes.Object: The issue as GitHub answers it.
        """
        self.logger.debug("Reading the issue #%d.", number)
        issue = self._graphql(self.ISSUE, number)["issue"]
        assert isinstance(issue, dict)
        return issue

    def _close_issue(self, number: int) -> None:
        """Close an issue as completed and remember it.

        Args:
            number (int): The issue.
        """
        self.gh.output(
            [
                "api",
                "-X",
                "PATCH",
                f"repos/{self.repo}/issues/{number}",
                "-f",
                "state=closed",
                "-f",
                "state_reason=completed",
                "--silent",
            ]
        )
        self.closed.append(number)
        self.logger.info("Closed issue #%d.", number)
        self.emit(f"🏁 Closed #{number}.")

    def _milestone_of(self, issue: JsonTypes.Object) -> Optional[int]:
        """Return the number of an issue's milestone.

        Args:
            issue (JsonTypes.Object): The issue as GitHub answers it.

        Returns:
            Optional[int]: The milestone, or ``None`` when the issue has none.
        """
        self.logger.debug("Reading the milestone of an issue.")
        milestone = issue.get("milestone")
        if isinstance(milestone, dict) and isinstance(milestone.get("number"), int):
            number = milestone["number"]
            assert isinstance(number, int)
            return number
        return None

    def _all_children_closed(self, number: int) -> bool:
        """Tell whether a parent issue is open and every one of its sub-issues is closed.

        Args:
            number (int): The parent issue.

        Returns:
            bool: ``True`` when the parent can be closed. An issue this run closed counts as closed.
        """
        self.logger.debug("Checking the children of #%d.", number)
        issue = self._graphql(self.CHILDREN, number)["issue"]
        assert isinstance(issue, dict)
        children = issue.get("subIssues")
        if issue.get("state") != "OPEN" or not isinstance(children, dict):
            return False
        nodes = children.get("nodes")
        if not isinstance(nodes, list) or not nodes or children.get("totalCount") != len(nodes):
            return False
        for node in nodes:
            assert isinstance(node, dict)
            if node.get("state") != "CLOSED" and node.get("number") not in self.closed:
                return False
        return True

    def _close_milestone(self, number: int) -> None:
        """Close a milestone that holds no open issue any more, once.

        Args:
            number (int): The milestone.
        """
        milestone = json.loads(self.gh.output(["api", f"repos/{self.repo}/milestones/{number}"]))
        if milestone.get("state") != "open":
            return
        listed = self.gh.output(
            [
                "api",
                f"repos/{self.repo}/issues?milestone={number}&state=open&per_page=100",
                "--paginate",
                "--jq",
                ".[].number",
            ]
        )
        left = [int(n) for n in listed.split() if n.isdigit() and int(n) not in self.closed]
        if left:
            self.emit(f"Milestone {milestone.get('title', number)} keeps {len(left)} open issues.")
            return
        self.gh.output(
            ["api", "-X", "PATCH", f"repos/{self.repo}/milestones/{number}", "-f", "state=closed", "--silent"]
        )
        self.milestones_closed.append(number)
        self.logger.info("Closed milestone %d.", number)
        self.emit(f"🏆 Closed milestone {milestone.get('title', number)}.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def issues_of(self, pr: int) -> List[int]:
        """Return the issues a merged pull request closes, or none when it is not merged.

        Args:
            pr (int): The pull request.

        Returns:
            List[int]: The issues GitHub links to it and those its body names with a closing keyword, sorted.
        """
        self.logger.debug("Reading the pull request #%d.", pr)
        data = self._graphql(self.PULL_REQUEST, pr)["pullRequest"]
        assert isinstance(data, dict)
        if data.get("merged") is not True:
            self.logger.info("The pull request #%d is not merged.", pr)
            self.emit(f"#{pr} is not merged: nothing to close.")
            return []
        numbers: Set[int] = set()
        references = data.get("closingIssuesReferences")
        nodes = references.get("nodes") if isinstance(references, dict) else None
        if isinstance(nodes, list):
            for node in nodes:
                if isinstance(node, dict) and isinstance(node.get("number"), int):
                    number = node["number"]
                    assert isinstance(number, int)
                    numbers.add(number)
        body = data.get("body")
        if isinstance(body, str):
            numbers |= {int(found) for found in self.CLOSING.findall(body)}
        return sorted(numbers)

    def close_done(self, numbers: List[int]) -> None:
        """Close these issues, then every parent whose sub-issues are all closed, then their empty milestones.

        Args:
            numbers (List[int]): The issues the work finished.

        Notes:
            - **GitHub's counts lag behind its writes:** a parent's ``subIssuesSummary`` or a milestone's
              ``open_issues`` read just after a close can still count the child as open. So a parent is judged only
              once every issue of the batch is handled, from the state of each of its sub-issues, and every issue this
              run closed counts as closed; a milestone is judged from the list of its open issues, the same way.
            - **A parent with an open sub-issue stays open**, and so does a milestone with an open issue: only what
              is entirely done is closed.
        """
        self.logger.debug("Closing %d issues and their parents.", len(numbers))
        milestones: List[int] = []
        parents: List[int] = []
        seen: Set[int] = set()
        queue = list(numbers)
        while queue or parents:
            if not queue:
                parent = parents.pop(0)
                if parent not in seen and self._all_children_closed(parent):
                    queue.append(parent)
                continue
            number = queue.pop(0)
            if number in seen:
                continue
            seen.add(number)
            issue = self._issue(number)
            if issue.get("state") == "OPEN":
                self._close_issue(number)
            milestone = self._milestone_of(issue)
            if milestone is not None and milestone not in milestones:
                milestones.append(milestone)
            above = issue.get("parent")
            if isinstance(above, dict) and above.get("state") == "OPEN" and isinstance(above.get("number"), int):
                parent_number = above["number"]
                assert isinstance(parent_number, int)
                if parent_number not in parents:
                    parents.append(parent_number)
        for milestone in milestones:
            self._close_milestone(milestone)
