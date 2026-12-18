from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands
from bootstrap_harness.tickets.tree.state.done_definition import DoneDefinition


class CheckRepository:
    """The repository the checks of a ticket judge: its git directories, its open tickets and their own files.

    Attributes:
        ROOT (Path): The root of the repository that holds this package, where the evidence of the checks is written.
        STATE_FOLDER (str): The folder of git's common directory where each open ticket records its state.
        STATE_FILE (str): The state of one open ticket, with the files it owns (TKT-16).
        TICKET_ID (re.Pattern[str]): A ticket ID, such as ``T0.10``.
        runner (CheckCommands): Runs git.
        done (DoneDefinition): The definition of done (TKT-23), whose tickets are never open.
        logger (Logger): Logger instance.

    Notes:
        ``ROOT`` is found from this file, as ``checks.py`` found it from its own before it was converted (TKT-33):
        the command file puts its own ``.claude/scripts`` first on ``sys.path``, so the root is always that of the
        checkout it runs from.
    """

    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    STATE_FOLDER: ClassVar[str] = "erp"
    STATE_FILE: ClassVar[str] = "state.json"
    TICKET_ID: ClassVar[re.Pattern[str]] = re.compile(r"T\d{1,2}\.\d{2}")

    def __init__(
        self,
        runner: Optional[CheckCommands] = None,
        done: Optional[DoneDefinition] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the access to the repository.

        Args:
            runner (Optional[CheckCommands]): Runs git. Defaults to a new one.
            done (Optional[DoneDefinition]): The definition of done. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.runner = runner if runner else CheckCommands()
        self.done = done if done else DoneDefinition()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _base_ref(self, base: str, where: Path) -> str:
        """Return the reference a ticket's changes are measured from: ``origin/<base>``, else ``<base>``, else ``HEAD``.

        Args:
            base (str): The branch the ticket's branch left.
            where (Path): The checkout.

        Returns:
            str: The first of ``origin/<base>`` and ``<base>`` that exists, ``HEAD`` when neither does.

        Notes:
            **The local branch is never updated by the harness** (TKT-24): the shared checkout follows
            ``origin/develop``, so a local ``develop`` lags far behind it. From its old merge base, a file that
            ``develop`` added later and the ticket deleted or moved exists neither there nor in the working tree, so it
            was not listed and the clean tree kept it (T1.37, 214 old paths listed from the stale branch, 638 from
            ``origin/develop``). The remote ref is the base, as in ``DevelopBase`` and ``CleanTrees`` (TKT-6).
        """
        for ref in (f"origin/{base}", base):
            if self.runner.run(["git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"], cwd=where)[0] == 0:
                return ref
        self.logger.debug("Neither origin/%s nor %s exists: the changes are measured from HEAD.", base, base)
        return "HEAD"

    ############################
    # Publicly Exposed Methods #
    ############################

    def common_dir(self, root: Optional[Path] = None) -> Optional[Path]:
        """Return git's common directory of a checkout (the main checkout's ``.git``).

        Args:
            root (Optional[Path]): The checkout, ``ROOT`` by default.

        Returns:
            Optional[Path]: The folder, or None outside a repository.
        """
        where = root if root is not None else self.ROOT
        code, out = self.runner.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=where)
        if code != 0 or not out.strip():
            self.logger.debug("%s is no git checkout: it has no common directory.", where)
            return None
        return Path(out.strip())

    def main_checkout(self, root: Optional[Path] = None) -> Path:
        """Return the main checkout of the repository a checkout belongs to.

        Args:
            root (Optional[Path]): The checkout, ``ROOT`` by default.

        Returns:
            Path: The main checkout, ``root`` itself when it is no linked worktree.
        """
        where = root if root is not None else self.ROOT
        common = self.common_dir(where)
        main = common.parent if common is not None and common.name == ".git" else where
        self.logger.debug("The main checkout of %s is %s.", where, main)
        return main

    def recorded_paths(self, state: Path) -> Optional[List[str]]:
        """Return the ``paths`` a ticket's ``state.json`` records.

        Args:
            state (Path): The ``state.json`` of the ticket.

        Returns:
            Optional[List[str]]: The paths, or None when the file or the list is missing.
        """
        paths = json.loads(state.read_text(encoding="utf-8")).get("paths") if state.is_file() else None
        if not isinstance(paths, list):
            self.logger.debug("%s records no paths.", state)
            return None
        return [str(path) for path in paths]

    def own_paths(self, ticket: str, root: Optional[Path] = None) -> Optional[List[str]]:
        """Return the files and folders a ticket recorded as its own (TKT-16).

        Args:
            ticket (str): The ticket ID.
            root (Optional[Path]): The checkout, ``ROOT`` by default.

        Returns:
            Optional[List[str]]: The paths, or None when the ticket recorded none.
        """
        if not ticket:
            self.logger.debug("No ticket is given: it has no recorded paths.")
            return None
        common = self.common_dir(root)
        if common is None:
            self.logger.debug("No git common directory: %s has no recorded paths.", ticket)
            return None
        return self.recorded_paths(common / self.STATE_FOLDER / ticket / self.STATE_FILE)

    def changed_files(self, base: str, ticket: str = "", root: Optional[Path] = None) -> List[str]:
        """Return the files the ticket changed since its branch left the base, untracked files included.

        Args:
            base (str): The branch the ticket's branch left, ``develop`` by default, read as ``origin/develop`` when
                the remote has it.
            ticket (str): The ticket ID, whose own files are kept when it recorded them.
            root (Optional[Path]): The checkout, ``ROOT`` by default.

        Returns:
            List[str]: The changed paths, sorted, empty when the merge base cannot be found.

        Notes:
            - The ticket's work stays uncommitted until the ticket is done (TKT-5): the working tree, untracked files
              included, is compared with the point where the branch left the base.
            - **``--no-renames``**: with rename detection, a moved file is listed by its new path only, so the clean
              tree would keep it at its old one (T1.37 moved ``backend/services/`` and uv refused the workspace). Both
              paths are listed, and the new one is added while the old one is removed (TKT-6).
            - **The base is ``origin/<base>`` when it exists**, never a stale local branch (TKT-24). ``checks.py``
              fetches it before listing the files.
            - Several tickets share the checkout (TKT-16): when the ticket recorded its own files, only those are
              checked, so another ticket's half-done work never fails it.
        """
        where = root if root is not None else self.ROOT
        ref = self._base_ref(base, where)
        code, merge_base = self.runner.run(["git", "merge-base", ref, "HEAD"], cwd=where)
        if code != 0:
            self.logger.debug("No merge base of %s and HEAD: no changed file.", ref)
            return []
        _, tracked = self.runner.run(["git", "diff", "--no-renames", "--name-only", merge_base.strip()], cwd=where)
        _, untracked = self.runner.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=where)
        found = sorted({line for line in f"{tracked}\n{untracked}".splitlines() if line})
        own = self.own_paths(ticket, where)
        if own is None:
            self.logger.debug("%s recorded no file of its own: %d files changed.", ticket, len(found))
            return found
        kept = [name for name in found if any(name == path or name.startswith(path.rstrip("/") + "/") for path in own)]
        self.logger.debug("%d of %d changed files are %s's own.", len(kept), len(found), ticket)
        return kept

    def open_ticket_files(self, main: Path) -> Dict[str, List[str]]:
        """Return the files of every open ticket (TKT-16), its recorded folders expanded from the main checkout.

        Args:
            main (Path): The main checkout.

        Returns:
            Dict[str, List[str]]: The files of each open ticket, by ticket ID.

        Notes:
            - A recorded path that the main checkout no longer has is listed too: the ticket deleted it.
            - **A done ticket holds no file** (TKT-23): a state it left behind is skipped (L-106).
        """
        common = self.common_dir(main)
        states = common / self.STATE_FOLDER if common is not None else None
        recorded: Dict[str, List[str]] = {}
        for folder in sorted(states.iterdir()) if states is not None and states.is_dir() else []:
            paths = self.recorded_paths(folder / self.STATE_FILE) if self.TICKET_ID.fullmatch(folder.name) else None
            if paths is not None:
                recorded[folder.name] = paths
        done = self.done.done_tickets(main, among=set(recorded))
        found: Dict[str, List[str]] = {}
        for ticket, paths in recorded.items():
            if ticket in done:
                self.logger.info("%s is done (%s): the state it left holds no file.", ticket, done[ticket])
                continue
            files = []
            for path in paths:
                if path.endswith("/") or (main / path).is_dir():
                    top = main / path.rstrip("/")
                    files += sorted(str(f.relative_to(main)) for f in top.rglob("*.py") if "__pycache__" not in f.parts)
                else:
                    files.append(path)
            found[ticket] = files
        self.logger.debug("%d open tickets recorded their files.", len(found))
        return found
