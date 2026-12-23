from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.tree.git.git_trees import GitTrees
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class TicketReads:
    """What the ticket tree tells about a ticket without changing it: its status and the diff of its work (TKT-11).

    Attributes:
        git (TicketGit): Runs git.
        trees (GitTrees): Writes the trees.
        states (TicketStates): Reads the tickets' states.
        homes (TicketHomes): Finds the tickets' homes.
        logger (Logger): Logger instance.

    Notes:
        - A ticket started before TKT-5 dropped intermediate commits has one commit per task (``<ID> K01: ...``) on its
          branch ``ticket/<ID>``: those tasks count as integrated too, so that its re-run still continues where it
          stopped (TKT-11).
        - **A task whose definition changed since its integration is not listed as integrated** (TKT-11): its
          ``files``, ``brief``, ``done_when`` or ``interface`` in ``PLAN.md`` are no longer those recorded when it was
          integrated, so ``status`` lists it under ``changed`` and the next run runs it again. Its dependants stay
          integrated.
        - **A file a worker blames is checked before it is given to it** (TKT-19, L-135): ``unchanged`` tells which
          files the ticket and its pending hand-offs left as the ticket's base has them, so that the workflow runs the
          check the worker named and, when it passes, retries the worker instead of giving it the file.
    """

    def __init__(
        self,
        git: Optional[TicketGit] = None,
        trees: Optional[GitTrees] = None,
        states: Optional[TicketStates] = None,
        homes: Optional[TicketHomes] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reads.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            trees (Optional[GitTrees]): Writes the trees. Defaults to new ones on ``git``.
            states (Optional[TicketStates]): Reads the states. Defaults to new ones on ``git``.
            homes (Optional[TicketHomes]): Finds the homes. Defaults to new ones on ``git``.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.trees = trees if trees else GitTrees(self.git)
        self.states = states if states else TicketStates(self.git)
        self.homes = homes if homes else TicketHomes(self.git)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _handed_off(self, home: Path, ticket: str) -> Set[str]:
        """Return every path the ticket's pending hand-offs change, both paths of a file moved.

        Args:
            home (Path): The ticket's home.
            ticket (str): The ticket ID.

        Returns:
            Set[str]: The paths, relative to the repository.
        """
        names: Set[str] = set()
        pending = self.states.state_dir(home, ticket) / self.states.PENDING
        for record in sorted(pending.glob("*.json")) if pending.is_dir() else []:
            meta = json.loads(record.read_text(encoding="utf-8"))
            listed = meta.get("files") if isinstance(meta, dict) else None
            for line in listed if isinstance(listed, list) else []:
                names.update(str(line).split("\t")[1:])
        self.logger.debug("The pending hand-offs of %s change %d paths.", ticket, len(names))
        return names

    def _as_at_base(self, home: Path, name: str) -> bool:
        """Tell whether a file is in ``HEAD`` and the home holds it as ``HEAD`` and ``origin/develop`` have it.

        Args:
            home (Path): The ticket's home.
            name (str): The path, relative to the repository.

        Returns:
            bool: ``True`` when it is in ``HEAD``, has no change in the home, staged or not, and, when
            ``origin/develop`` is known, is the same there.
        """
        if self.git.command(home, "cat-file", "-e", f"HEAD:{name}", check=False)[0] != 0:
            self.logger.debug("%s is not in HEAD.", name)
            return False
        if self.git.command(home, "diff", "--quiet", "HEAD", "--", name, check=False)[0] != 0:
            self.logger.debug("%s has a change in the home.", name)
            return False
        develop = f"{self.git.REMOTE}/{self.git.DEVELOP}"
        if self.git.command(home, "rev-parse", "--verify", "--quiet", f"{develop}^{{commit}}", check=False)[0] != 0:
            return True
        return self.git.command(home, "diff", "--quiet", develop, "HEAD", "--", name, check=False)[0] == 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def status(self, top: Path, ticket: str) -> JsonTypes.Object:
        """Return the integrated task IDs still current, those changed since, and the last integrated tree.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.

        Returns:
            JsonTypes.Object: The ticket, its integrated tasks, those changed since their integration (under
            ``changed``, and then not under ``integrated``), its last tree and its own files.
        """
        state = self.states.load_state(top, ticket)
        integrated = self.states.integrated_ids(state)
        branch = f"{self.homes.LEGACY_PREFIX}{ticket}"
        develop = self.git.DEVELOP
        if self.git.branch_exists(top, branch) and self.git.branch_exists(top, develop):
            subjects = self.git.command(top, "log", f"{develop}..{branch}", "--format=%s")[1].splitlines()
            pattern = re.compile(rf"^{re.escape(ticket)} (K\d{{2}}):")
            committed = [found.group(1) for found in map(pattern.match, reversed(subjects)) if found]
            integrated = [*[task for task in dict.fromkeys(committed) if task not in integrated], *integrated]
            self.logger.debug("%d tasks of %s are committed on %s.", len(committed), ticket, branch)
        changed = self.states.changed_ids(top, ticket, state)
        return {
            "ticket": ticket,
            "integrated": [task for task in integrated if task not in changed],
            "changed": list(changed),
            "tree": state.get("tree") or "",
            "paths": list(self.states.ticket_paths(state, ticket)),
        }

    def diff(self, top: Path, ticket: str, from_tree: Optional[str], name_only: bool) -> str:
        """Return the diff of the ticket's uncommitted work, from ``HEAD`` or from an earlier integrated tree.

        Args:
            top (Path): The checkout the command runs in.
            ticket (str): The ticket ID.
            from_tree (Optional[str]): The tree to start from, ``HEAD`` when ``None``.
            name_only (bool): Whether to list the files and their status only.

        Returns:
            str: The diff, of the ticket's own files only.
        """
        self.logger.debug("Diff: top %s, ticket %s.", top, ticket)
        top = self.homes.require_home(top, ticket)
        base = from_tree or self.git.head(top)
        options = ["--name-status"] if name_only else ["--no-color"]
        paths = self.states.ticket_paths(self.states.load_state(top, ticket), ticket)
        return self.git.command(top, "diff", *options, base, self.trees.snapshot(top), "--", *paths)[1]

    def unchanged(self, top: Path, ticket: str, paths: List[str]) -> Tuple[JsonTypes.Object, int]:
        """Tell which files the ticket and its pending hand-offs left as the ticket's base has them (TKT-19, L-135).

        Args:
            top (Path): The checkout the command runs in.
            ticket (str): The ticket ID.
            paths (List[str]): The files a worker blamed.

        Returns:
            Tuple[JsonTypes.Object, int]: ``unchanged`` and ``changed``, each sorted; and 0 when one file at least is
            unchanged, else 1.

        Notes:
            - A file is unchanged when it is in ``HEAD`` of the home, the home holds it as ``HEAD`` has it (nothing
              staged or not), ``origin/develop`` has it the same when it is known, it is not one of the ticket's own
              files, and no pending hand-off of the ticket changes it.
            - **A file the ticket changed, or that is not in ``HEAD``, is never unchanged**: the workflow then gives
              it to the task as before (LV-P0-02).
        """
        home = self.homes.require_home(top, ticket)
        own = self.states.ticket_paths(self.states.load_state(home, ticket), ticket)
        handed = self._handed_off(home, ticket)
        names = sorted({name.strip().removeprefix("./") for name in paths if name.strip()})
        same: List[str] = []
        for name in names:
            mine = any(name == path or name.startswith(path.rstrip("/") + "/") or path == "." for path in own)
            if not mine and name not in handed and self._as_at_base(home, name):
                same.append(name)
        changed = [name for name in names if name not in same]
        self.logger.info("%d of %d blamed files of %s are unchanged.", len(same), len(names), ticket)
        return {"unchanged": list(same), "changed": list(changed)}, 0 if same else 1
