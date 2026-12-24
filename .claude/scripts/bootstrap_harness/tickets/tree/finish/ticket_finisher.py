from __future__ import annotations

# Standard library imports
import json
import shutil
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set

# First-party imports
from bootstrap_harness.docs.readme_sources import ReadmeSources
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.tree.documents.changes_table import ChangesTable
from bootstrap_harness.tickets.tree.documents.ticket_documents import TicketDocuments
from bootstrap_harness.tickets.tree.finish.commit_trailers import CommitTrailers
from bootstrap_harness.tickets.tree.finish.local_merge import LocalMerge
from bootstrap_harness.tickets.tree.finish.lock_rebuilder import LockRebuilder
from bootstrap_harness.tickets.tree.finish.ticket_publisher import TicketPublisher
from bootstrap_harness.tickets.tree.git.git_trees import GitTrees
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.lock.home_lock import HomeLock
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.rebuild.branch_rebuild import BranchRebuild
from bootstrap_harness.tickets.tree.scope.push_scope import PushScope
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates
from bootstrap_harness.tickets.tree.work.ticket_integrator import TicketIntegrator


class TicketFinisher:
    """The one commit of a finished ticket on the shared branch, then its push or its local merge (TKT-5, TKT-15).

    Attributes:
        FIXUP_BODY (str): The body of a fix-up commit.
        BLOB_MODE (str): The mode a rebuilt or derived file is committed with when the index holds no mode for it.
        notes (List[str]): The notes for the person, in the order they arise: the command prints them on stderr.
        git (TicketGit): Runs git.
        trees (GitTrees): Writes the trees.
        states (TicketStates): Reads and removes the tickets' states.
        homes (TicketHomes): Finds the tickets' homes.
        table (ChangesTable): Rewrites the changes table before the commit.
        documents (TicketDocuments): Checks the documents before the commit.
        locks (LockRebuilder): Rebuilds the lock files from the ticket's own files.
        publisher (TicketPublisher): Pushes the branch and opens its pull request.
        merge (LocalMerge): Merges the branch into ``develop`` when there is no remote.
        integrator (TicketIntegrator): Removes the worktrees of the hand-offs left.
        signature (CommitTrailers): Writes the sign-off and the co-author lines that end the commit.
        rebuild (BranchRebuild): Rebuilds the branch's commits on ``origin/develop`` when develop moved.
        scope (PushScope): Refuses a push whose commits change a file outside the ticket's scope.
        lock (HomeLock): The lock of the home a finish or a fix-up runs in.
        logger (Logger): Logger instance.

    Notes:
        - The commit holds only the ticket's own files: it is built on a temporary index from ``HEAD`` and those
          files, so the other running tickets' work is never staged (TKT-16).
        - **The commit holds no README graph** (TKT-29, L-144): a file of a ``.graphify/`` folder is derived and drawn
          only when a phase ends, so a stray edit of one in the ticket's home, even under a folder the ticket owns or
          named in its state, is left uncommitted (``ReadmeSources.GRAPH_PATHSPEC``), and no graph is drawn.
        - **A ticket with no state commits nothing** (L-123): its first finish removed the state, so a finish run again
          only publishes the commit the branch holds. Its own files are never read from the empty state, whose
          ``["."]`` is the whole shared checkout: T5.22's second finish committed 74 files of other tickets and of the
          person that way, and pushed them. A state written before TKT-16 (``["."]``) is refused on the shared branch.
        - **Nothing is pushed when a commit to push changes a file outside the ticket's scope** (``PushScope``): its
          own files, its folder, the files finish draws again, and the files its published commits already hold.
        - **Finish rebuilds the branch on ``origin/develop`` first when develop moved** (UC-F5-08 step 3): the branch's
          commits and the ticket's work are replayed on it, the generated files regenerated, and the result reports
          ``rebuilt``. A ticket already on ``origin/develop`` finishes as before (D47).
        - **READMEs that are the only conflicts of that rebuild are merged as at the gate** (``mark_readmes``, L-139):
          each is written with its three-way merge and conflict markers, as ``SharedBranch.move_to`` does for
          ``prepare`` (L-126), nothing is committed nor pushed, and the result lists them under ``readmes``. Once both
          sides are kept in each, finish runs again with them named ``resolved``. T8.03's finish refused on two READMEs
          of ``qa/`` and its run ended without its pull request. Any other conflict still refuses, and nothing changes.
        - **Finish never publishes a commit that does not land on the current ``origin/develop``** (L-121): just before
          the push, it fetches ``develop`` again and, when ``develop`` moved while the locks were rebuilt,
          rebuilds the branch on it once more (``develop_moved``), at most ``BranchRebuild.LANDING_ATTEMPTS`` times
          (``BranchRebuild.land``, which ``refresh`` shares). A generated file that conflicts (a lock file, a graph of
          a ``.graphify/`` folder, the importers map) takes the new base's version, and the importers map is written
          again from the merged code; a conflict on any other file stops the finish with the files named, and nothing
          is published. T5.22's finish drew its graphs for 21 minutes after its first check, while #388 and #389
          merged: its pull request #390 conflicted on three graphs, and GitHub cannot merge a conflict.
        - **A branch whose published commits the rebuild rewrote is pushed with a lease on the head the remote had
          before the finish fetched** (``TicketPublisher.republish``), never with a bare ``--force-with-lease`` after a
          fetch, which would overwrite a commit pushed since. So running ``finish`` again repairs a published branch
          that conflicts with ``develop``: it rebuilds it there, then pushes it to its open pull request.
        - Once the commit is pushed or merged, the state is removed whatever the pull request step did: a failed pull
          request step is reported under ``pull_request_error`` for the person to finish by hand.
        - **A commit whose push failed is published by the next finish** (TKT-23): on 2026-11-28 GitHub refused a push
          while ``automerge`` merged and deleted ``feature/tickets``, the commit stayed local, and a second finish
          found nothing to commit.
        - **A finished ticket whose pull request goes red is fixed by ``fixup``** (L-70): a second commit of the ticket
          on the shared branch, ``<ID>: <subject>``, pushed to the same open pull request. Before it, no harness
          command could commit once ``finish`` had removed the state, and T0.09's fix went through a branch made by
          hand (#179).
        - **A finish or a fix-up holds the lock of its home only** (``HomeLock``): ``finish.lock`` in the main
          checkout, which every running ticket shares, and a lock of its own in a ticket's own home, so the tickets of
          different homes finish at once. Only the local merge into ``develop``, with no remote, changes a shared
          branch from an own home: it holds ``finish.lock`` around that step alone.
    """

    FIXUP_BODY: ClassVar[str] = "A fix of the ticket's open pull request, committed by ticket_tree.py fixup (TKT-15)."
    BLOB_MODE: ClassVar[str] = "100644"

    def __init__(
        self,
        notes: List[str],
        git: Optional[TicketGit] = None,
        trees: Optional[GitTrees] = None,
        states: Optional[TicketStates] = None,
        homes: Optional[TicketHomes] = None,
        table: Optional[ChangesTable] = None,
        documents: Optional[TicketDocuments] = None,
        locks: Optional[LockRebuilder] = None,
        publisher: Optional[TicketPublisher] = None,
        merge: Optional[LocalMerge] = None,
        integrator: Optional[TicketIntegrator] = None,
        signature: Optional[CommitTrailers] = None,
        rebuild: Optional[BranchRebuild] = None,
        scope: Optional[PushScope] = None,
        lock: Optional[HomeLock] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the finish.

        Args:
            notes (List[str]): The notes for the person, shared with the other parts of the command.
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            trees (Optional[GitTrees]): Writes the trees. Defaults to new ones on ``git``.
            states (Optional[TicketStates]): Reads the states. Defaults to new ones on ``git``.
            homes (Optional[TicketHomes]): Finds the homes. Defaults to new ones on ``git``.
            table (Optional[ChangesTable]): Rewrites the changes table. Defaults to a new one.
            documents (Optional[TicketDocuments]): Checks the documents. Defaults to a new one on ``table``.
            locks (Optional[LockRebuilder]): Rebuilds the locks. Defaults to the one of ``rebuild``, else to a new one.
            publisher (Optional[TicketPublisher]): Pushes the branch. Defaults to a new one.
            merge (Optional[LocalMerge]): Merges the branch locally. Defaults to a new one.
            integrator (Optional[TicketIntegrator]): Removes the worktrees. Defaults to a new one.
            signature (Optional[CommitTrailers]): Writes the last lines of the commit. Defaults to new ones on ``git``.
            rebuild (Optional[BranchRebuild]): Rebuilds the branch on develop. Defaults to a new one on ``locks``.
            scope (Optional[PushScope]): Judges the files of the push. Defaults to a new one on ``git``.
            lock (Optional[HomeLock]): The lock of the home. Defaults to a new one on ``git`` and ``homes``.
            logger (Optional[Logger]): Logger instance.
        """
        self.notes = notes
        self.git = git if git else TicketGit()
        self.trees = trees if trees else GitTrees(self.git)
        self.states = states if states else TicketStates(self.git)
        self.homes = homes if homes else TicketHomes(self.git)
        self.table = table if table else ChangesTable(self.git, self.trees, self.states, self.homes)
        self.documents = documents if documents else TicketDocuments(self.table)
        self.locks = (
            locks if locks else rebuild.locks if rebuild else LockRebuilder(notes, git=self.git, trees=self.trees)
        )
        self.publisher = publisher if publisher else TicketPublisher(notes, self.git)
        self.integrator = (
            integrator if integrator else TicketIntegrator(notes, self.git, self.trees, self.states, self.homes)
        )
        self.signature = signature if signature else CommitTrailers(self.git)
        self.merge = merge if merge else LocalMerge(notes, self.git, self.signature)
        self.lock = lock if lock else HomeLock(self.git, self.homes)
        self.rebuild = (
            rebuild
            if rebuild
            else BranchRebuild(notes, self.git, self.trees, self.states, self.homes, locks=self.locks, lock=self.lock)
        )
        self.scope = scope if scope else PushScope(self.git, self.states)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _ticket_title(self, home: Path, ticket: str) -> str:
        """Return the title of the ticket's ``TICKET.md``.

        Args:
            home (Path): The ticket's home.
            ticket (str): The ticket ID.

        Returns:
            str: The title (``T0.07: Set up the continuous integration``), or the ticket ID.

        Notes:
            - **The title starts at the ticket ID, any icon before it left out** (L-155): the heading
              ``# 🎫 T9.05: Install scripts`` gives the subject ``T9.05: Install scripts``, which every reader of the
              branch's commits (``TicketPublisher.TICKET_SUBJECT``, ``PushScope``, ``fixup``) takes for the ticket's.
        """
        self.logger.debug("Ticket title: home %s, ticket %s.", home, ticket)
        ticket_md = home / self.states.ticket_folder(ticket) / "TICKET.md"
        if ticket_md.is_file():
            for line in ticket_md.read_text(encoding="utf-8").splitlines():
                if line.startswith("# "):
                    heading = line[2:].strip()
                    match = TicketPublisher.TICKET_SUBJECT.match(heading)
                    if match and match.group(1) == ticket and heading[: match.start(1)].strip():
                        self.logger.debug("Left the icon %r out of the title of %s.", heading[: match.start(1)], ticket)
                        heading = heading[match.start(1) :]
                    return heading or ticket
        return ticket

    def _commit_paths(
        self, home: Path, paths: List[str], title: str, body: str, contents: Optional[Dict[str, bytes]] = None
    ) -> str:
        """Commit only some paths of the working tree on the current branch; every other change stays uncommitted.

        Args:
            home (Path): The ticket's home.
            paths (List[str]): The ticket's own files.
            title (str): The subject of the commit.
            body (str): Its body.
            contents (Optional[Dict[str, bytes]]): Files committed with this content instead of the working tree's.

        Returns:
            str: The commit.

        Raises:
            SETicketTreeError: When git has no identity to sign the commit off with, or a git step fails.

        Notes:
            - The message is the title, the body, then the sign-off and the co-author lines (DCO, D376): the
              identity is read before anything is written, so a refusal leaves the branch as it was.
            - The commit is built on a temporary index from ``HEAD`` and these paths, so the other tickets' work is
              never staged; the real index then follows the new ``HEAD`` for these paths only. A file of ``contents``
              (a rebuilt lock file, a formatted Python file, the importers map) is committed with that content and the
              mode the index gives it, so an executable script stays executable, and its working copy is left as it
              is.
            - **No file of a ``.graphify/`` folder is staged** (L-144): a path that is a graph is left out, and the
              graphs under a folder given are excluded, so a stray graph edit stays uncommitted in the home.
            - **A mode-only change is committed only for a file named itself** (L-159, ``_keep_modes``): one found
              under a folder or ``.`` keeps ``HEAD``'s mode.
        """
        trailers = self.signature.trailers(home)
        present = [
            path
            for path in paths
            if path == "." or (home / path).exists() or self.git.command(home, "ls-tree", "HEAD", "--", path)[1]
        ]
        staged = [path for path in present if not self.locks.derived.is_graph(path)]
        if len(staged) < len(present):
            self.logger.info(
                "Left %d README graphs out of the commit: drawn when the phase ends.", len(present) - len(staged)
            )
        old = self.git.head(home)
        with tempfile.TemporaryDirectory() as folder:
            index = Path(folder) / "index"
            self.git.command(home, "read-tree", "HEAD", index=index)
            if staged:
                self.git.command(home, "add", "-A", "--", *staged, ReadmeSources.GRAPH_PATHSPEC, index=index)
            self._keep_modes(home, index, set(staged))
            for name, content in (contents or {}).items():
                blob_file = Path(folder) / "blob"
                blob_file.write_bytes(content)
                blob_id = self.git.command(home, "hash-object", "-w", str(blob_file))[1]
                staged = self.git.command(home, "ls-files", "--stage", "--", name, index=index)[1].split()
                mode = staged[0] if staged else self.BLOB_MODE
                self.git.command(home, "update-index", "--add", "--cacheinfo", f"{mode},{blob_id},{name}", index=index)
            tree = self.git.command(home, "write-tree", index=index)[1]
        commit = self.git.command(home, "commit-tree", tree, "-p", old, "-m", title, "-m", body, "-m", trailers)[1]
        branch = f"refs/heads/{self.git.current_branch(home)}"
        self.git.command(home, "update-ref", "-m", f"ticket_tree finish: {title}", branch, commit, old)
        self.git.command(home, "reset", "--quiet", "--", *present, *(contents or {}))
        self.logger.info("Committed %s as %s.", title, commit)
        return commit

    def _keep_modes(self, home: Path, index: Path, named: Set[str]) -> List[str]:
        """Put back ``HEAD``'s mode on each staged file whose only change is its mode, unless it is named itself.

        Args:
            home (Path): The ticket's home.
            index (Path): The temporary index of the commit.
            named (Set[str]): The paths given to the commit.

        Returns:
            List[str]: The files whose mode was put back, sorted.

        Notes:
            - A file a ticket only writes keeps its mode, but a checkout written without it, as ``move_to`` did before
              L-159, staged ``100755 -> 100644`` for a script the ticket never changed (#471). A file the ticket names
              itself may still change its mode on purpose.
        """
        raw = self.git.command(
            home, "diff", "--cached", "--raw", "--no-abbrev", "-z", "--no-renames", "HEAD", index=index
        )[1]
        fields = raw.split("\0")
        kept: List[str] = []
        for meta, name in zip(fields[0::2], fields[1::2], strict=False):
            parts = meta.lstrip(":").split(" ")
            if len(parts) < 5 or parts[4] != "M" or parts[2] != parts[3] or parts[0] == parts[1] or name in named:
                continue
            self.git.command(home, "update-index", "--cacheinfo", f"{parts[0]},{parts[2]},{name}", index=index)
            kept.append(name)
        if kept:
            self.logger.warning("Kept HEAD's mode of %d files whose only change is their mode: %s", len(kept), kept)
        return sorted(kept)

    def _own_paths(self, home: Path, ticket: str, state: JsonTypes.Object) -> List[str]:
        """Return the ticket's own files to commit: none when it has no state.

        Args:
            home (Path): The ticket's home.
            ticket (str): The ticket ID.
            state (JsonTypes.Object): The ticket's state, as ``load_state`` returns it.

        Returns:
            List[str]: The files and folders, sorted; empty when the ticket has no state.

        Raises:
            SETicketTreeError: When the state records no own files (``["."]``, written before TKT-16) and the home is
                the shared branch, where the whole checkout holds the other tickets' work.

        Notes:
            - **Each file is a repository path, listed once** (``TicketStates.ticket_paths``, L-172): a state that names
              ``.claude/worktrees/<name>/mkdocs.yml`` commits ``mkdocs.yml``, and git is never handed an ignored path
              of a worker worktree (T9.15).
        """
        if not self.states.has_state(home, ticket):
            self.logger.info("%s has no state: finish commits nothing, it only publishes.", ticket)
            return []
        paths = self.states.ticket_paths(state, ticket)
        if paths == ["."] and self.git.current_branch(home) == self.homes.SHARED_BRANCH:
            self.logger.error("Refused finish: the state of %s records no own files.", ticket)
            raise SETicketTreeError(
                f"The state of {ticket} records no own files: it was written before TKT-16. "  # noqa: E501
                f"Finish commits only a ticket's own files, never the whole shared checkout. "
                f"Nothing was committed."
            )
        return paths

    def _cleanup_ticket(self, home: Path, ticket: str) -> None:
        """Remove a finished ticket's state, the worktrees of its hand-offs and the link to its folder (TKT-27).

        Args:
            home (Path): The ticket's home.
            ticket (str): The ticket ID.
        """
        folder = self.states.state_dir(home, ticket)
        pending = folder / self.states.PENDING
        for meta_path in sorted(pending.glob("*.json")) if pending.is_dir() else []:
            self.integrator.remove_worktree(home, json.loads(meta_path.read_text(encoding="utf-8")))
        shutil.rmtree(folder, ignore_errors=True)
        link = self.git.main_checkout(home) / self.states.ticket_folder(ticket).rstrip("/")
        if link.is_symlink():
            link.unlink()
        self.logger.debug("Removed the state of %s.", ticket)

    def _unpublished_commit(self, home: Path, ticket: str) -> str:
        """Return the ticket's commit on the shared branch when no remote branch holds it yet.

        Args:
            home (Path): The ticket's home.
            ticket (str): The ticket ID.

        Returns:
            str: The commit, or an empty string.
        """
        self.logger.debug("Unpublished commit: home %s, ticket %s.", home, ticket)
        code, listed = self.git.command(
            home, "log", "--format=%H %s", "HEAD", "--not", f"--remotes={self.git.REMOTE}", check=False
        )
        for line in listed.splitlines() if code == 0 else []:
            sha, _, subject = line.partition(" ")
            match = TicketPublisher.TICKET_SUBJECT.match(subject)
            if match and match.group(1) == ticket and subject[match.end(1) :].startswith(":"):
                return sha
        return ""

    def _rewritten(self, home: Path, published: str) -> bool:
        """Tell whether the branch no longer holds its published head, which ``develop`` does not hold either.

        Args:
            home (Path): The ticket's home.
            published (str): The head the remote had for the branch before the finish fetched, or an empty string.

        Returns:
            bool: ``True`` when a rebuild rewrote commits of an open pull request, so a plain push would be refused.
        """
        if not published:
            self.logger.debug("The branch was never published: a plain push.")
            return False
        holds = self.git.command(home, "merge-base", "--is-ancestor", published, "HEAD", check=False)[0] == 0
        onto = f"{self.git.REMOTE}/{self.git.DEVELOP}"
        merged = self.git.command(home, "merge-base", "--is-ancestor", published, onto, check=False)[0] == 0
        self.logger.debug("Published head %s: held %s, merged %s.", published, holds, merged)
        return not holds and not merged

    def _publish(
        self,
        home: Path,
        ticket: str,
        open_pull_request: bool,
        published: str,
        own: List[str],
        resolved: Optional[List[str]] = None,
    ) -> JsonTypes.Object:
        """Land the branch on the current ``origin/develop``, then push it and open or update its pull request.

        Args:
            home (Path): The ticket's home.
            ticket (str): The ticket ID.
            open_pull_request (bool): Whether to open or update the pull request after the push.
            published (str): The head the remote had for the branch before the finish fetched, or an empty string.
            own (List[str]): The ticket's own files, empty when it has no state, which bound what the push may change.
            resolved (Optional[List[str]]): The files already merged with ``develop`` by hand, whose working copy is
                kept when they conflict.

        Returns:
            JsonTypes.Object: The push and its pull request, with ``develop_moved`` when the branch was rebuilt, and
            ``old`` and ``new`` when it replaced a published head.

        Raises:
            SETicketTreeError: When ``BranchRebuild.land`` refuses, a commit to push changes a file outside the ticket's
                scope (``PushScope``), or the push fails. Nothing is pushed before the scope is checked.
        """
        landed = self.rebuild.land(home, f"ticket_tree.py finish --ticket {ticket}", resolved)
        self.scope.refuse_outside(home, ticket, own, published)
        if self._rewritten(home, published):
            pushed = self.publisher.republish(home, ticket, published, open_pull_request)
        else:
            pushed = self.publisher.publish(home, ticket, open_pull_request)
        if landed is not None:
            pushed["develop_moved"] = landed
        self.logger.info("Published %s from %s.", ticket, home)
        return pushed

    def _fixup_locked(self, home: Path, ticket: str, subject: str, paths: List[str]) -> JsonTypes.Object:
        """Commit and push the fix of a finished ticket, the lock of its home held.

        Args:
            home (Path): The main checkout on the shared branch, or the ticket's own home on ``feature/<ID>``.
            ticket (str): The ticket ID.
            subject (str): What the fix does, after ``<ID>:`` in the commit's subject.
            paths (List[str]): The files of the fix.

        Returns:
            JsonTypes.Object: The commit, the branch, the paths committed, and the push with its pull request.

        Raises:
            SETicketTreeError: When the ticket has no commit waiting in an open pull request, a path is another open
                ticket's, or the paths hold no change.

        Notes:
            - In the ticket's own home no other open ticket shares its files, so the check of TKT-16 is left out.
        """
        branch = self.git.current_branch(home)
        if ticket not in [name for name, _ in self.publisher.tickets_on_branch(home)]:
            self.logger.error("Refused fixup: %s has no commit on %s that develop lacks.", ticket, branch)
            raise SETicketTreeError(
                f"{ticket} has no commit on {branch} that develop lacks. "  # noqa: E501
                "A fix-up only follows a finished ticket whose pull request is still open."
            )
        if not self.publisher.open_pull_requests(home, branch):
            self.logger.error("Refused fixup: no pull request of %s is open.", branch)
            raise SETicketTreeError(
                f"No pull request of {branch} is open. "  # noqa: E501
                f"A fix-up only updates the open pull request that holds {ticket}."
            )
        own_home = branch == self.homes.ticket_branch(ticket)
        owners = {} if own_home else self.states.owners_of_files(home, ticket)
        held = {path: self.states.owner_of(path, owners) for path in paths}
        taken = sorted(f"{path} ({owner})" for path, owner in held.items() if owner)
        if taken:
            self.logger.error("Refused fixup: %d paths belong to other open tickets.", len(taken))
            raise SETicketTreeError(f"These files belong to other open tickets (TKT-16): {', '.join(taken)}.")
        if not self.git.command(home, "status", "--porcelain", "--", *paths)[1].strip():
            self.logger.error("Refused fixup: the paths of %s hold no change.", ticket)
            raise SETicketTreeError(f"There is nothing to commit in {', '.join(paths)}.")
        commit = self._commit_paths(home, paths, f"{ticket}: {subject}", self.FIXUP_BODY)
        result: JsonTypes.Object = {"commit": commit, "branch": branch, "paths": sorted(paths)}
        result.update(self.publisher.publish(home, ticket, True))
        self.logger.info("Pushed the fix-up %s of %s.", commit, ticket)
        return result

    def _finish_locked(
        self,
        home: Path,
        ticket: str,
        open_pull_request: bool,
        resolved: Optional[List[str]] = None,
        mark_readmes: bool = False,
    ) -> JsonTypes.Object:
        """Commit and publish the ticket, the lock of its home held.

        Args:
            home (Path): The ticket's home.
            ticket (str): The ticket ID.
            open_pull_request (bool): Whether to open or update the pull request after the push.
            resolved (Optional[List[str]]): The files already merged with ``develop`` by hand, whose working copy is
                kept when they conflict.
            mark_readmes (bool): Whether READMEs that are the only conflicts with ``develop`` get their merge with
                conflict markers, instead of a refusal (L-139).

        Returns:
            JsonTypes.Object: The commit, the home, the tasks, the locks rebuilt, and the push or merge; or, when
            READMEs were written with their conflict markers, the home and those READMEs (``readmes``), nothing
            committed.

        Raises:
            SETicketTreeError: When ``.rej`` files are left, the state records no own files on the shared branch,
                nothing is to commit, the documents have problems, the branch does not land on the current
                ``origin/develop``, a commit to push changes a file outside the ticket's scope, or a step of the
                commit, the push or the merge fails.
        """
        left = self.trees.rejects(home)
        if left:
            self.logger.error("Refused finish: %d .rej files are left.", len(left))
            raise SETicketTreeError(f"Resolve and delete these .rej files first: {', '.join(left)}.")
        remote = self.git.has_remote(home)
        published = self.publisher.published_head(home, self.git.current_branch(home)) if remote else ""
        rebuilt = (
            self.rebuild.rebuild(home, resolved, mark_readmes=mark_readmes)
            if remote and self.rebuild.behind(home)
            else None
        )
        readmes = rebuilt.get(self.rebuild.shared.READMES_KEY) if rebuilt is not None else None
        if isinstance(readmes, list) and readmes:
            self.logger.warning("Finish of %s waits for %d READMEs to be merged with develop.", ticket, len(readmes))
            return {"home": str(home), "committed": False, self.rebuild.shared.READMES_KEY: list(readmes)}
        state = self.states.load_state(home, ticket)
        paths = self._own_paths(home, ticket, state)
        graphs = ReadmeSources.GRAPH_PATHSPEC
        changed = bool(paths) and bool(
            self.git.command(home, "diff", "--name-only", "HEAD", self.trees.snapshot(home), "--", *paths, graphs)[1]
        )
        if not changed:
            pending = self._unpublished_commit(home, ticket) if remote else ""
            if not pending:
                self.logger.error("Refused finish: %s has nothing to commit.", ticket)
                raise SETicketTreeError("There is nothing to commit for this ticket.")
            resumed: JsonTypes.Object = {
                "commit": pending,
                "home": str(home),
                "tasks": list(self.states.integrated_ids(state)),
            }
            resumed.update(self._publish(home, ticket, open_pull_request, published, paths, resolved))
            resumed["resumed"] = True
            if rebuilt is not None:
                resumed["rebuilt"] = rebuilt
            self._cleanup_ticket(home, ticket)
            self.logger.info("Published the commit %s that an earlier finish made.", pending)
            return resumed
        self.table.regenerate(home, ticket)
        problems = self.documents.problems(home, ticket)
        if problems:
            self.logger.error("Refused finish: the documents of %s have %d problems.", ticket, len(problems))
            raise SETicketTreeError("Fix the ticket's documents before its commit (TKT-14):\n" + "\n".join(problems))
        title = self._ticket_title(home, ticket)
        tasks = self.states.integrated_ids(state)
        locks, notes = self.locks.rebuilt_locks(home, paths)
        self.notes.extend(f"note: {note}" for note in notes)
        commit = self._commit_paths(home, paths, title, f"Tasks: {', '.join(tasks) or 'none recorded'}.", locks)
        result: JsonTypes.Object = {"commit": commit, "home": str(home), "tasks": list(tasks)}
        result["locks"] = {name: "rebuilt from the ticket's own files" for name in sorted(locks)}
        if rebuilt is not None:
            result["rebuilt"] = rebuilt
        if remote:
            result.update(self._publish(home, ticket, open_pull_request, published, paths, resolved))
        else:
            with self.lock.shared(home):
                merged = self.merge.merge_locally(home, ticket)
            result.update({"pushed": False, "merge": merged, "branch": self.git.DEVELOP})
        self._cleanup_ticket(home, ticket)
        return result

    ############################
    # Publicly Exposed Methods #
    ############################

    def finish(
        self,
        top: Path,
        ticket: str,
        open_pull_request: bool = True,
        resolved: Optional[List[str]] = None,
        mark_readmes: bool = False,
    ) -> JsonTypes.Object:
        """Commit the ticket's own files once on the shared branch, then publish it or merge it locally.

        Args:
            top (Path): The checkout the command runs in.
            ticket (str): The ticket ID.
            open_pull_request (bool): Whether to open or update the pull request after the push.
            resolved (Optional[List[str]]): The files already merged with ``develop`` by hand (``--resolved``), whose
                working copy is kept when they conflict.
            mark_readmes (bool): Whether READMEs that are the only conflicts with ``develop`` get their merge with
                conflict markers, instead of a refusal (``--mark-readmes``, L-139).

        Returns:
            JsonTypes.Object: The commit, the home, the tasks, the locks rebuilt, and the push or merge; or, when
            READMEs were written with their conflict markers, the home and those READMEs (``readmes``), nothing
            committed.

        Notes:
            - One finish runs at a time in one home: the main checkout's lock serialises the finishes there, and a
              ticket's own home has a lock of its own, so it never waits for the finishes of other homes (``HomeLock``).
        """
        self.logger.debug("Finish: top %s, ticket %s.", top, ticket)
        home = self.homes.require_home(top, ticket)
        with self.lock.held(home):
            return self._finish_locked(home, ticket, open_pull_request, resolved, mark_readmes)

    def fixup(self, top: Path, ticket: str, subject: str, paths: List[str]) -> JsonTypes.Object:
        """Commit a fix of a finished ticket whose pull request is open, as a second commit of it, and push it.

        Args:
            top (Path): The checkout the command runs in: the main checkout on the shared branch, or the ticket's
                own home on its own branch ``feature/<ID>``, either with a remote.
            ticket (str): The ticket ID.
            subject (str): What the fix does, after ``<ID>:`` in the commit's subject.
            paths (List[str]): The files of the fix, changed in the working tree.

        Returns:
            JsonTypes.Object: The commit, the branch, the paths committed, and the push with its pull request.

        Raises:
            SETicketTreeError: When the checkout is on neither the shared branch nor the ticket's own branch, has no
                remote, the subject is empty, or ``_fixup_locked`` refuses.

        Notes:
            - Only the paths given are committed, on a temporary index as ``finish`` does: the running tickets' work
              stays uncommitted (TKT-16).
            - One fix-up or finish runs at a time in one home: they share its lock (``HomeLock``).
            - A ticket in a home of its own is fixed there, on ``feature/<ID>``, where a hand commit is refused.
            - **Run from the main checkout, a fix-up of a ticket with a home of its own is made in that home**
              (L-160): its pull request is the one of ``feature/<ID>``, and ``feature/tickets`` holds none of its
              commits, so the fix-up of T6.09's #471 was refused from the main checkout. The paths are read in the
              home.
        """
        own = self.homes.find_home(top, ticket)
        if own is not None and own.resolve() != top.resolve() and not self.homes.is_worker(top):
            self.logger.info("%s has a home of its own, %s: the fix-up is made there.", ticket, own)
            top = own
        branch = self.git.current_branch(top)
        accepted = (self.homes.SHARED_BRANCH, self.homes.ticket_branch(ticket))
        if branch not in accepted or not self.git.has_remote(top):
            self.logger.error("Refused fixup: %s is not %s or %s of a checkout with a remote.", branch, *accepted)
            raise SETicketTreeError(
                f"Run fixup in the main checkout on {accepted[0]}, or in {ticket}'s own home on {accepted[1]}, "  # noqa: E501
                "with its remote. "
                f"This checkout is on {branch or 'no branch'}."
            )
        if not subject.strip():
            self.logger.error("Refused fixup: the subject is empty.")
            raise SETicketTreeError("Give the fix a --subject: what it fixes, for the commit's subject.")
        with self.lock.held(top):
            return self._fixup_locked(top, ticket, subject.strip(), paths)
