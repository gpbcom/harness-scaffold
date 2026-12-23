from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class MissingPrerequisites:
    """The merged prerequisites of a ticket that the checkout it would start in does not hold yet (TKT-16).

    Attributes:
        REFRESH (str): The harness's command that brings a ticket's checkout up to ``develop``.
        EXPLAIN (str): The file whose commit on ``develop`` makes a ticket merged (TKT-14), ``{ticket}`` its ID.
        git (TicketGit): Runs git.
        states (TicketStates): Reads the tickets recorded in a checkout.
        homes (TicketHomes): Finds a ticket's own home.
        logger (Logger): Logger instance.

    Notes:
        - **A ticket lives in its own home** (``<repository>-tickets/<ID>/`` on ``feature/<ID>``) **when it has one,
          otherwise in the main checkout on** ``feature/tickets``: its workers' worktrees are made from that
          checkout's ``HEAD``. On 2026-12-23 T3.11 was merged by #473, so ``check --ticket T3.12`` printed nothing,
          but ``feature/tickets`` sat 11 commits behind ``origin/develop``: the workers started without T3.11.
        - **The checkout is judged as ``prepare`` leaves it**: ``prepare`` moves the main checkout to
          ``origin/develop`` when it is on ``develop``, or on ``feature/tickets`` with no other ticket recorded there
          and no commit of its own, and an own home with no commit of its own. Such a checkout holds every merged
          prerequisite once prepared, so it is not judged. A main checkout on any other branch is refused by
          ``prepare`` itself.
        - **Only a prerequisite merged on ``develop`` is looked for**: its ``EXPLAIN.md`` is in the tree of
          ``origin/develop`` (``DoneDefinition.merged_tickets``), and the commit that added it, the ticket's one
          commit (TKT-5), must be an ancestor of the checkout's ``HEAD``. A prerequisite done only because its issue is
          closed is not in that tree, so it has no commit to look for and is never judged here; one committed on
          ``feature/tickets`` only is held by the shared branch already.
        - When the commit cannot be found (a shallow clone, TKT-24), the checkout holds the prerequisite when its
          ``EXPLAIN.md`` is in the tree of ``HEAD``.
        - **The rule moves no branch**: it names ``ticket_tree.py refresh --ticket <ID>``, whose ``follow_develop``
          moves the checkout and keeps every running ticket's uncommitted work. A ``feature/tickets`` holding commits
          of its own is no problem here: ``follow_develop`` refuses it, with its own reason.
    """

    REFRESH: ClassVar[str] = "python3 .claude/scripts/tickets/ticket_tree.py refresh --ticket"
    EXPLAIN: ClassVar[str] = "docs/tickets/{ticket}/EXPLAIN.md"

    def __init__(
        self,
        git: Optional[TicketGit] = None,
        states: Optional[TicketStates] = None,
        homes: Optional[TicketHomes] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the missing prerequisites.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            states (Optional[TicketStates]): Reads the recorded tickets. Defaults to new ones on ``git``.
            homes (Optional[TicketHomes]): Finds the homes. Defaults to new ones on ``git``.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.states = states if states else TicketStates(self.git)
        self.homes = homes if homes else TicketHomes(self.git)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_ancestor(self, top: Path, older: str, newer: str) -> bool:
        """Tell whether a commit is an ancestor of another, or the same one.

        Args:
            top (Path): A checkout of the repository.
            older (str): The commit that should come first.
            newer (str): The commit that should hold it.

        Returns:
            bool: True when ``newer`` holds ``older``.
        """
        return self.git.command(top, "merge-base", "--is-ancestor", older, newer, check=False)[0] == 0

    def _start(self, main: Path, ticket: str, ref: str) -> Tuple[Path, str, str]:
        """Return the checkout a ticket would start in, its branch, and the commit it would start from.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.
            ref (str): The reference of ``develop``.

        Returns:
            Tuple[Path, str, str]: The checkout, its branch, and its ``HEAD``; the commit is empty when ``prepare``
            moves the checkout to ``ref`` itself, or refuses it.
        """
        home = self.homes.find_home(main, ticket)
        if home is not None:
            head = self.git.head(home)
            moved = self._is_ancestor(home, head, ref)
            self.logger.debug("%s lives in its own home %s, moved by prepare: %s.", ticket, home, moved)
            return home, self.git.current_branch(home), "" if moved else head
        branch = self.git.current_branch(main)
        if branch != self.homes.SHARED_BRANCH:
            self.logger.debug("The main checkout is on %s: prepare starts %s from %s.", branch, ticket, ref)
            return main, branch, ""
        head = self.git.head(main)
        others = [other for other in self.states.states_in(main) if other != ticket]
        moved = not others and self._is_ancestor(main, head, ref)
        self.logger.debug(
            "%s starts in the main checkout beside %d tickets, moved by prepare: %s.", ticket, len(others), moved
        )
        return main, branch, "" if moved else head

    def _holds(self, home: Path, commit: str, dep: str, ref: str) -> bool:
        """Tell whether a commit holds a prerequisite merged on ``develop``.

        Args:
            home (Path): The checkout.
            commit (str): The commit the ticket would start from.
            dep (str): The prerequisite, merged on ``ref``.
            ref (str): The reference of ``develop``.

        Returns:
            bool: True when the commit that added its ``EXPLAIN.md`` on ``ref`` is an ancestor of ``commit``, or,
            that commit not found, when ``commit`` holds its ``EXPLAIN.md``.
        """
        explain = self.EXPLAIN.format(ticket=dep)
        added = self.git.command(home, "log", "-1", "--format=%H", "--diff-filter=A", ref, "--", explain, check=False)
        if added[0] == 0 and added[1]:
            self.logger.debug("%s was merged by %s.", dep, added[1])
            return self._is_ancestor(home, added[1], commit)
        self.logger.debug("The commit that merged %s is not in this clone: its tree is read instead.", dep)
        return self.git.command(home, "cat-file", "-e", f"{commit}:{explain}", check=False)[0] == 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self, main: Path, ticket: str, deps: List[str], merged: Set[str], ref: str) -> List[str]:
        """Return one sentence per merged prerequisite the checkout a ticket would start in does not hold.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket that would start.
            deps (List[str]): Its prerequisites.
            merged (Set[str]): The tickets merged on ``ref``.
            ref (str): The reference of ``develop``.

        Returns:
            List[str]: The problems, none when the checkout holds every merged prerequisite.
        """
        looked = [dep for dep in deps if dep in merged]
        if not looked:
            self.logger.debug("%s has no merged prerequisite to look for.", ticket)
            return []
        home, branch, commit = self._start(main, ticket, ref)
        if not commit or self._is_ancestor(home, ref, commit):
            self.logger.debug("%s starts from a commit that holds %s.", ticket, ref)
            return []
        missing = [dep for dep in looked if not self._holds(home, commit, dep, ref)]
        if missing:
            self.logger.info("%s in %s lacks %s, merged on %s.", branch, home, ", ".join(missing), ref)
        return [
            f"{dep} is merged on {ref}, but {branch} in {home} does not hold it yet, so {ticket} would start without "
            f"it: bring it up to {ref} with {self.REFRESH} {ticket}, and wait for it (stale base)."
            for dep in missing
        ]
