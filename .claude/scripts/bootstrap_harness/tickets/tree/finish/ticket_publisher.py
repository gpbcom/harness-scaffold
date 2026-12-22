from __future__ import annotations

# Standard library imports
import json
import re
import subprocess
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError


class TicketPublisher:
    """The push of the shared branch and its pull request to ``develop``, labelled ``automerge`` (TKT-15, TKT-28).

    Attributes:
        TICKET_SUBJECT (re.Pattern[str]): The subject of a ticket's commit, ``T0.07: <title>``, after any icon.
        AUTOMERGE_LABEL (str): The label ``automerge.yml`` merges a pull request by.
        PULLS_API (str): The REST path of the pull requests, filled in by ``gh api``.
        ISSUES_API (str): The REST path of the issues.
        GITHUB_STATE (str): The record of the board's issues, written by ``board.py bootstrap``.
        PULL_REQUEST_ERROR (str): The key of a result whose pull request step failed after the push.
        ERROR_NAME (str): The name the note of a failed pull request step gives its error.
        BODY_NOTE (str): The paragraph of every pull request body.
        BODY_MERGE (str): The last line of every pull request body.
        PROTECTED (Tuple[str, ...]): The branches a republication never pushes to (TKT-15, TKT-25).
        notes (List[str]): The notes for the person, in the order they arise: the command prints them on stderr.
        git (TicketGit): Runs git.
        logger (Logger): Logger instance.

    Notes:
        - **An open pull request is updated through the REST API, never ``gh pr edit``**, whose GraphQL query fails on
          the deprecated Projects (classic) (L-30, L-36). ``gh api`` fills in ``{owner}`` and ``{repo}`` from the
          checkout's remote.
        - The note of a failed pull request step names its error ``TicketTreeError``, as it did before the error became
          ``SETicketTreeError`` (TKT-33): the stderr of the command does not change.
        - The body has one ``Closes #<issue>`` per ticket committed on the branch and not on ``develop`` yet.
        - **A ticket's commit is recognised after a leading icon** (``TICKET_SUBJECT``, L-155): the restyle of the
          ticket documents gave ``TICKET.md``'s heading an icon, so T9.05's commit read ``🎫 T9.05: Install scripts``.
          The shared pull request #463 kept the title ``Tickets T8.05, T5.09`` and no ``Closes`` line for T9.05, and
          ``tickets.py watch``, which reads the same commits (``TicketLedger.finished_tickets``), printed
          ``CAN START T9.05`` for a ticket already pushed. ``finish`` no longer writes the icon in the subject
          (``TicketFinisher``), and the subjects listed here start at the ticket ID.
        - **A branch rebuilt after its publication is pushed again by ``republish`` only**, with a lease on the head
          the remote had when it was last fetched, never to ``develop`` or ``master``: ``refresh`` rebuilt T4.11's
          branch of the open pull request #358, whose conflict GitHub could not resolve, and no harness command could
          push it (L-105).
    """

    TICKET_SUBJECT: ClassVar[re.Pattern[str]] = re.compile(r"^\W*(T\d+\.\d{2})[: ]")
    AUTOMERGE_LABEL: ClassVar[str] = "automerge"
    PULLS_API: ClassVar[str] = "repos/{owner}/{repo}/pulls"
    ISSUES_API: ClassVar[str] = "repos/{owner}/{repo}/issues"
    GITHUB_STATE: ClassVar[str] = ".claude/github.json"
    PULL_REQUEST_ERROR: ClassVar[str] = "pull_request_error"
    ERROR_NAME: ClassVar[str] = "TicketTreeError"
    BODY_NOTE: ClassVar[str] = (
        "One commit per ticket (TKT-5), each worked by the harness and reviewed by the person before the push "
        "(TKT-18). Each ticket's `docs/tickets/<ID>/` holds its EXPLAIN.md, IMPLEMENTATION.md, REVIEW.md and "
        "PROGRESS.md."
    )
    BODY_MERGE: ClassVar[str] = "Merged into `develop` by the `automerge` workflow once the checks pass (TKT-15)."
    PROTECTED: ClassVar[Tuple[str, ...]] = ("develop", "master", "main")

    def __init__(self, notes: List[str], git: Optional[TicketGit] = None, logger: Optional[Logger] = None) -> None:
        """Create the publication.

        Args:
            notes (List[str]): The notes for the person, shared with the other parts of the command.
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.notes = notes
        self.git = git if git else TicketGit()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _issue_number(self, top: Path, ticket: str) -> Optional[int]:
        """Return the GitHub issue of a ticket, from ``.claude/github.json``.

        Args:
            top (Path): The ticket's home.
            ticket (str): The ticket ID.

        Returns:
            Optional[int]: The issue number, or ``None`` when the board does not know the ticket.
        """
        self.logger.debug("Issue number: top %s, ticket %s.", top, ticket)
        for checkout in (top, self.git.main_checkout(top)):
            path = checkout / self.GITHUB_STATE
            if path.is_file():
                issue = json.loads(path.read_text(encoding="utf-8")).get("issues", {}).get(ticket, {})
                if isinstance(issue, dict) and isinstance(issue.get("number"), int):
                    return int(issue["number"])
        return None

    def _subjects(self, home: Path, base: str, head: str) -> List[str]:
        """Return the subjects of the commits ``head`` holds and ``base`` lacks, merge commits left out.

        Args:
            home (Path): The ticket's home.
            base (str): The commit the branch is compared with, ``origin/develop``.
            head (str): The head of the branch.

        Returns:
            List[str]: The subjects, oldest first.
        """
        listing = self.git.command(home, "log", "--reverse", "--no-merges", "--format=%s", f"{base}..{head}")[1]
        return [line for line in listing.splitlines() if line]

    def _refuse_republish(self, home: Path, ticket: str, branch: str, published: str) -> None:
        """Refuse a republication that would push to a protected branch or lose a commit of the published head.

        Args:
            home (Path): The ticket's home.
            ticket (str): The ticket ID.
            branch (str): The branch to push.
            published (str): The head the remote had when it was last fetched.

        Raises:
            SETicketTreeError: When the branch is protected, holds no commit of the ticket that ``develop`` lacks, lacks
                the published head's commits, or lacks a commit of its own that the published head holds.
        """
        if branch in self.PROTECTED:
            self.logger.error("Refused the republication of the protected branch %s.", branch)
            raise SETicketTreeError(f"{branch} changes only through pull requests (TKT-15): it is never pushed here.")
        if ticket not in [name for name, _ in self.tickets_on_branch(home)]:
            self.logger.error("Refused the republication: %s has no commit on %s.", ticket, branch)
            raise SETicketTreeError(
                f"{ticket} has no commit on {branch} that develop lacks. "  # noqa: E501
                "Nothing was pushed."
            )
        if self.git.command(home, "merge-base", "--is-ancestor", "HEAD", published, check=False)[0] == 0:
            self.logger.error("Refused the republication: %s is behind its published head.", branch)
            raise SETicketTreeError(
                f"{branch} lacks commits of its published head {published}. "  # noqa: E501
                "Nothing was pushed."
            )
        onto = f"{self.git.REMOTE}/{self.git.DEVELOP}"
        rebuilt = self._subjects(home, onto, "HEAD")
        lost = [subject for subject in self._subjects(home, onto, published) if subject not in rebuilt]
        if lost:
            self.logger.error("Refused the republication: %d published commits would be lost.", len(lost))
            raise SETicketTreeError(
                f"The published {branch} holds commits the rebuilt one lacks: {'; '.join(lost)}. "  # noqa: E501
                "Nothing was pushed."
            )

    ############################
    # Publicly Exposed Methods #
    ############################

    def tickets_on_branch(self, home: Path) -> List[Tuple[str, str]]:
        """Return the ticket commits of the branch that ``develop`` does not hold yet.

        Args:
            home (Path): The ticket's home.

        Returns:
            List[Tuple[str, str]]: Each ticket and the subject of its commit from the ticket ID on, oldest first.
        """
        self.logger.debug("Tickets on branch: home %s.", home)
        develop = self.git.DEVELOP
        base = f"{self.git.REMOTE}/{develop}" if self.git.has_remote(home) else develop
        subjects = self.git.command(home, "log", "--reverse", "--format=%s", f"{base}..HEAD", check=False)[1]
        found: List[Tuple[str, str]] = []
        for subject in subjects.splitlines():
            match = self.TICKET_SUBJECT.match(subject)
            if match and match.group(1) not in [ticket for ticket, _ in found]:
                found.append((match.group(1), subject[match.start(1) :]))
        return found

    def open_pull_requests(self, home: Path, branch: str) -> List[JsonTypes.Value]:
        """Return the open pull request of a branch, as ``gh pr list`` gives it.

        Args:
            home (Path): The ticket's home.
            branch (str): The branch.

        Returns:
            List[JsonTypes.Value]: The pull requests listed, or nothing when ``gh`` gave no answer.
        """
        code, listed = self.run_tool(
            home, "gh", "pr", "list", "--head", branch, "--state", "open", "--json", "number,url"
        )
        try:
            found = json.loads(listed) if code == 0 and listed else []
        except json.JSONDecodeError:
            self.logger.debug("gh pr list printed no JSON.")
            found = []
        return found if isinstance(found, list) else []

    def run_tool(self, cwd: Path, *args: str) -> Tuple[int, str]:
        """Run a command other than git (``gh``, a sibling script).

        Args:
            cwd (Path): The folder it runs in.
            *args (str): The command and its arguments.

        Returns:
            Tuple[int, str]: Its exit code, and its standard output, or its standard error when it printed nothing;
            127 when the command is not installed.
        """
        try:
            result = subprocess.run(list(args), cwd=cwd, capture_output=True, text=True, check=False)
        except FileNotFoundError:
            self.logger.debug("%s is not installed.", args[0])
            return 127, f"{args[0]} is not installed."
        return result.returncode, (result.stdout.strip() or result.stderr.strip())

    def pull_request(self, home: Path, branch: str) -> str:
        """Open the pull request of a branch to ``develop``, or update the open one.

        Args:
            home (Path): The ticket's home.
            branch (str): The branch pushed.

        Returns:
            str: The URL of the pull request.

        Raises:
            SETicketTreeError: When the pull request cannot be opened or updated.
        """
        tickets = self.tickets_on_branch(home)
        lines = []
        for ticket, subject in tickets:
            number = self._issue_number(home, ticket)
            lines.append(f"Closes #{number}: {subject}" if number else f"{subject} (no issue)")
        body = "\n".join([*lines, "", self.BODY_NOTE, "", self.BODY_MERGE])
        title = tickets[0][1] if len(tickets) == 1 else f"Tickets {', '.join(ticket for ticket, _ in tickets)}"
        label = self.AUTOMERGE_LABEL
        self.run_tool(
            home,
            "gh",
            "label",
            "create",
            label,
            "--color",
            "0e8a16",
            "--force",
            "--description",
            "Merged into develop once CI passes",
        )
        found = self.open_pull_requests(home, branch)
        if found and isinstance(found[0], dict):
            pull_number, url = found[0].get("number"), str(found[0].get("url") or "")
            updates = (
                ("api", "-X", "PATCH", f"{self.PULLS_API}/{pull_number}", "-f", f"title={title}", "-f", f"body={body}"),
                ("api", "-X", "POST", f"{self.ISSUES_API}/{pull_number}/labels", "-f", f"labels[]={label}"),
            )
            for update in updates:
                code, output = self.run_tool(home, "gh", *update)
                if code != 0:
                    self.logger.error("gh api exited with %d.", code)
                    raise SETicketTreeError(f"The branch is pushed but its pull request could not be updated: {output}")
            self.logger.info("Updated the pull request %s.", url)
            return url
        code, url = self.run_tool(
            home,
            "gh",
            "pr",
            "create",
            "--base",
            self.git.DEVELOP,
            "--head",
            branch,
            "--title",
            title,
            "--body",
            body,
            "--label",
            label,
        )
        if code != 0:
            self.logger.error("gh pr create exited with %d.", code)
            raise SETicketTreeError(f"The branch is pushed but the pull request could not be opened: {url}")
        self.logger.info("Opened the pull request of %s.", branch)
        return url.splitlines()[-1]

    def publish(self, home: Path, ticket: str, open_pull_request: bool) -> JsonTypes.Object:
        """Push the branch that holds the ticket's commit and open or update its pull request (TKT-15).

        Args:
            home (Path): The ticket's home.
            ticket (str): The ticket ID.
            open_pull_request (bool): Whether to open or update the pull request after the push.

        Returns:
            JsonTypes.Object: Whether it pushed, the branch, and the pull request or the error of its step.

        Raises:
            SETicketTreeError: When the push fails.
        """
        branch = self.git.current_branch(home)
        remote = self.git.REMOTE
        code, output = self.git.command(home, "push", "--quiet", "--set-upstream", remote, branch, check=False)
        if code != 0:
            self.git.command(home, "fetch", "--quiet", "--prune", remote, check=False)
            code, output = self.git.command(home, "push", "--quiet", "--set-upstream", remote, branch, check=False)
        if code != 0:
            code, output = self.git.command(
                home, "push", "--quiet", "--force-with-lease", "--set-upstream", remote, branch, check=False
            )
        if code != 0:
            self.logger.error("git push %s %s exited with %d.", remote, branch, code)
            raise SETicketTreeError(f"git push {remote} {branch} failed: {output}")
        result: JsonTypes.Object = {"pushed": True, "branch": branch}
        if open_pull_request:
            try:
                result["pull_request"] = self.pull_request(home, branch)
            except SETicketTreeError as error:
                self.logger.info("The pull request step failed after the push (%s).", type(error).__name__)
                self.notes.append(f"note: the pull request step failed after the push ({self.ERROR_NAME}).")
                result[self.PULL_REQUEST_ERROR] = str(error)
                return result
            board = home / ".claude" / "scripts" / "github" / "board.py"
            if board.is_file():
                self.run_tool(home, sys.executable, str(board), "move", "--ticket", ticket, "--status", "review")
        return result

    def published_head(self, home: Path, branch: str) -> str:
        """Return the head the remote had for a branch when it was last fetched or pushed.

        Args:
            home (Path): The ticket's home.
            branch (str): The branch.

        Returns:
            str: The commit of ``refs/remotes/origin/<branch>``, or an empty string when the branch was never pushed.
        """
        ref = f"refs/remotes/{self.git.REMOTE}/{branch}"
        code, head = self.git.command(home, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}", check=False)
        self.logger.debug("Published head of %s: %s.", branch, head if code == 0 else "none")
        return head if code == 0 else ""

    def republish(self, home: Path, ticket: str, published: str, open_pull_request: bool = True) -> JsonTypes.Object:
        """Push a branch rebuilt after its publication, with a lease on its published head, and update its pull request.

        Args:
            home (Path): The ticket's home, on the branch of an open pull request.
            ticket (str): The ticket ID, whose commit the branch must hold.
            published (str): The head the remote had when it was last fetched, which the push replaces.
            open_pull_request (bool): Whether to update the pull request after the push (``finish --no-pull-request``
                leaves it).

        Returns:
            JsonTypes.Object: ``pushed``, ``branch``, ``old`` and ``new``, and the pull request or the error of its
            step. ``pushed`` is ``False`` when the remote already holds the head.

        Raises:
            SETicketTreeError: When ``_refuse_republish`` refuses, or the push fails because the remote branch moved
                since ``published``.

        Notes:
            - **The lease names the published head**, ``--force-with-lease=refs/heads/<branch>:<published>``: a commit
              pushed since the last fetch is never overwritten, and the push refuses instead.
            - Run again, it pushes nothing: the push moved the remote-tracking branch to the head (TKT-23).
        """
        branch = self.git.current_branch(home)
        head = self.git.head(home)
        if head == published:
            self.logger.info("%s is already published at %s.", branch, head)
            return {"pushed": False, "branch": branch, "old": published, "new": head}
        self._refuse_republish(home, ticket, branch, published)
        remote = self.git.REMOTE
        lease = f"--force-with-lease=refs/heads/{branch}:{published}"
        code, output = self.git.command(
            home, "push", "--quiet", lease, remote, f"HEAD:refs/heads/{branch}", check=False
        )
        if code != 0:
            self.logger.error("git push %s %s with a lease exited with %d.", remote, branch, code)
            raise SETicketTreeError(
                f"git push of {branch} with a lease on {published} failed: {output}. "  # noqa: E501
                f"The remote branch may have moved since it was fetched. "
                f"Fetch, look at {remote}/{branch}, then run again."
            )
        self.logger.info("Pushed the rebuilt %s: %s replaces %s.", branch, head, published)
        result: JsonTypes.Object = {"pushed": True, "branch": branch, "old": published, "new": head}
        if not open_pull_request:
            self.logger.debug("The pull request of %s is left as it is.", branch)
            return result
        try:
            result["pull_request"] = self.pull_request(home, branch)
        except SETicketTreeError as error:
            self.logger.info("The pull request step failed after the push (%s).", type(error).__name__)
            self.notes.append(f"note: the pull request step failed after the push ({self.ERROR_NAME}).")
            result[self.PULL_REQUEST_ERROR] = str(error)
        return result
