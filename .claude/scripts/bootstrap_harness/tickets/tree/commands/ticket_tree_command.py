from __future__ import annotations

# Standard library imports
import argparse
import json
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple, Union

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.team.integration.team_integrator import TeamIntegrator
from bootstrap_harness.team.models.exceptions import SETeamError
from bootstrap_harness.tickets.tree.documents.changes_table import ChangesTable
from bootstrap_harness.tickets.tree.documents.ticket_documents import TicketDocuments
from bootstrap_harness.tickets.tree.finish.ticket_finisher import TicketFinisher
from bootstrap_harness.tickets.tree.finish.ticket_publisher import TicketPublisher
from bootstrap_harness.tickets.tree.git.git_trees import GitTrees
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.rebuild.branch_rebuild import BranchRebuild
from bootstrap_harness.tickets.tree.state.own_home import OwnHome
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates
from bootstrap_harness.tickets.tree.work.shared_branch import SharedBranch
from bootstrap_harness.tickets.tree.work.ticket_integrator import TicketIntegrator
from bootstrap_harness.tickets.tree.work.ticket_reads import TicketReads
from bootstrap_harness.tickets.tree.work.ticket_tracker import TicketTracker
from bootstrap_harness.tickets.tree.work.worker_tree import WorkerTree


class TicketTreeCommand(HarnessCommand):
    """The command ``ticket_tree.py <command> --ticket <ID>``: the uncommitted work of a ticket, committed once (TKT-5).

    Attributes:
        USAGE (str): The description ``--help`` prints.
        COMMANDS (Tuple[str, ...]): The sub-commands, in the order of the usage.
        README_CONFLICT (int): The exit code of ``prepare``, ``follow-develop`` and ``finish`` when they wrote READMEs
            with their conflict markers instead of moving (``--mark-readmes``, L-126, L-139).
        README_RERUNS (Dict[str, str]): For each command that marks READMEs, the command to run once they are merged,
            with them named ``--resolved``: ``finish`` runs again itself, since ``follow-develop`` refuses a branch that
            holds a finished ticket's commit.
        notes (List[str]): The notes for the person, in the order they arise, printed on stderr at the end.
        git (TicketGit): Runs git.
        trees (GitTrees): Writes the trees and patches.
        states (TicketStates): Reads and writes the tickets' states.
        homes (TicketHomes): Finds the tickets' homes.
        shared (SharedBranch): Follows ``develop``.
        own_home (OwnHome): Prepares the ticket, in its own worktree when it shares a file with another one.
        rebuild (BranchRebuild): Replays the shared branch's own commits on ``origin/develop``.
        reads (TicketReads): Reads the status and the diff.
        worker (WorkerTree): Starts a worker and hands its work off.
        integrator (TicketIntegrator): Integrates the hand-offs.
        tracker (TicketTracker): Adds the coordinator's files to a ticket.
        table (ChangesTable): Prints, checks and writes the changes table.
        documents (TicketDocuments): Checks the documents.
        finisher (TicketFinisher): Commits and publishes the ticket.
        team (TeamIntegrator): Integrates the accepted handoffs of a team ticket.
        logger (Logger): Logger instance.

    Notes:
        Carry the uncommitted work of a ticket between worktrees, and commit it once, when the ticket is done (TKT-5,
        TKT-16). Its usage, which ``--help`` prints, is ``USAGE``: ``prepare``, ``home``, ``status``, ``start``,
        ``handoff``, ``integrate``, ``integrate-team``, ``track``, ``diff``, ``changes``, ``docs``, ``finish``,
        ``follow-develop``, ``refresh`` (``--push`` to republish a rebuilt branch whose pull request is open),
        ``fixup``, ``adopt`` and ``unchanged``, each with ``--ticket <ID>``. Each prints JSON (or the diff or
        table asked for) on stdout, and a failure on stderr with exit code 1; a ticket ID of the wrong shape exits 2.
        ``prepare``, ``follow-develop`` and ``finish`` with ``--mark-readmes`` exit 3 when the only files that
        conflict with ``develop`` are READMEs, written with their conflict markers and listed under ``readmes``.
        The work is done by the classes of ``bootstrap_harness.tickets.tree``.

        - The notes the classes report (a worktree that could not be removed, a pull request step that failed after
          the push, a lock not rebuilt) are printed on stderr once the work stops, in the order they arose, before
          the command's own message.
        - ``integrate-team`` calls the team integration through ``_integrate_team`` alone, and its error becomes a
          ``SETicketTreeError`` with the same message.
        - ``--brief`` on ``status`` and ``prepare`` prints ``path_count`` instead of the list ``paths``: the run gate
          reads neither, and a ticket of about 90 files printed it twice, some 40 KB that overflowed the runner (gap 5
          of T1.17, TKT-7). Without it, the output is unchanged.
    """

    USAGE: ClassVar[
        str
    ] = """Carry the uncommitted work of a ticket between worktrees, and commit it once, when the ticket is done (TKT-5, TKT-16).

Usage (any command but start and handoff may run from the main checkout or from the ticket's worktree):
    python3 .claude/scripts/tickets/ticket_tree.py prepare   --ticket T0.07 [--brief] [--mark-readmes]
    python3 .claude/scripts/tickets/ticket_tree.py home      --ticket T0.07
    python3 .claude/scripts/tickets/ticket_tree.py status    --ticket T0.07 [--brief]
    python3 .claude/scripts/tickets/ticket_tree.py start     --ticket T0.07                 (worker worktree, first step)
    python3 .claude/scripts/tickets/ticket_tree.py handoff   --ticket T0.07 --task K01      (worker worktree, last step)
    python3 .claude/scripts/tickets/ticket_tree.py integrate --ticket T0.07 --task K01 [--task K02 ...] [--resolved]
    python3 .claude/scripts/tickets/ticket_tree.py integrate-team --ticket T1.13 --contract <file> --handoff <file> [--handoff ...]
    python3 .claude/scripts/tickets/ticket_tree.py track     --ticket T0.07 --path <file> [--path ...]   (coordinator only)
    python3 .claude/scripts/tickets/ticket_tree.py adopt     --ticket T0.07 --task K07 --path <file> [--path ...] [--present-only]
    python3 .claude/scripts/tickets/ticket_tree.py unchanged --ticket T0.07 --path <file> [--path ...]
    python3 .claude/scripts/tickets/ticket_tree.py diff      --ticket T0.07 [--from TREE] [--name-only]
    python3 .claude/scripts/tickets/ticket_tree.py changes   --ticket T0.07 [--write | --check]
    python3 .claude/scripts/tickets/ticket_tree.py docs      --ticket T0.07                 (prints nothing when all is well)
    python3 .claude/scripts/tickets/ticket_tree.py follow-develop --ticket T0.07 [--resolved <file> ...] [--mark-readmes]
    python3 .claude/scripts/tickets/ticket_tree.py refresh   --ticket T0.07 [--resolved <file> ...] [--merged <file> ...] [--push]
    python3 .claude/scripts/tickets/ticket_tree.py finish    --ticket T0.07 [--no-pull-request] [--resolved <file> ...] [--mark-readmes]
    python3 .claude/scripts/tickets/ticket_tree.py fixup     --ticket T0.07 --subject <what it fixes> --path <file> [--path ...]

A ticket lives in the main checkout, on ``feature/tickets``, which the running tickets share. One that shares only
mergeable files (``pyproject.toml``, ``uv.lock``, ``mkdocs.yml``, a README, a graph) with a ticket not merged yet lives
in its own worktree, ``<repository>-tickets/<ID>/`` beside the main checkout, on ``feature/<ID>`` (TKT-15, TKT-16). Nothing is committed before ``finish``: the ticket's work stays uncommitted in its home. Instead of commits,
the script uses git *trees* (``git write-tree`` on a temporary index), which never appear in the history:

- ``prepare`` puts the main checkout on ``feature/tickets``, or creates the ticket's own worktree from
  ``origin/develop`` and moves its folder ``docs/tickets/<ID>/`` there, a link left in the main checkout until
  ``finish``. Run again, it keeps the home and its work, and moves an own worktree to ``origin/develop``.
- ``home`` prints the home's path. ``status`` prints the integrated tasks, the last integrated tree and the ticket's
  own files; a task whose ``files``, ``brief``, ``done_when`` or ``interface`` in ``PLAN.md`` changed since it was
  integrated is not listed as integrated but under ``changed``, and the next run runs it again (TKT-11); with ``--brief``, as ``prepare --brief``, it prints their number (``path_count``) instead of the list.
- ``start`` copies the home's uncommitted work into a fresh worker worktree, and records the tree it starts from in
  the worktree's git directory (``erp-base-tree``, also read by ``.claude/hooks/check_touched.py``). A worker created
  from another commit (``develop`` moved since the ticket started) is first moved to the home's commit. It first turns
  the Git LFS filter off in the worker's own config, when its LFS files are pointers: no git command of the worker
  runs ``git-lfs`` or downloads an image after that (``"lfs": "off"``, or ``"kept"``).
- ``handoff`` saves the worker's own changes, from that tree to its current files, as a patch in
  ``<git common dir>/erp/<ID>/pending/``. Run it again after any later change.
- ``integrate`` applies the hand-offs to the home in the order given, stops at the first conflict (with ``.rej``
  files to resolve by hand, then ``--resolved``), removes the integrated worktrees, and records the task ids (TKT-11).
  It prints the tree of the integrated work, which ``diff --from`` compares with later. A file that another open
  ticket already owns is never applied nor taken as this ticket's own (TKT-16, L-34): it is listed under ``refused``
  with its owner, and the rest of the hand-off is integrated. A file the task does not list is judged against
  ``PLAN.md`` (TKT-19): a new path under the task's own folders (a file's folder, or a new sub-folder of it) that no
  other task nor open ticket holds is applied, appended to the task's ``files`` (the view rendered again) and written
  in 📝 Events, listed under ``added``; a file of another task, or a new path elsewhere, is refused with its
  ``reason``, and then nothing of that hand-off is applied: its task is listed under ``blocked_handoffs`` with each
  such path in ``blocked_by``, its patch kept in ``refused/``, never half-applied. A derived file
  (``backend/models/importers.yaml``, a container folder's graph) belongs to no ticket: it is never applied from a
  hand-off, and is written again in the home once the hand-offs are in, listed under ``derived`` (TKT-16, TKT-29,
  D576).
- ``integrate-team`` (T1.13, UC-F25-33) cherry-picks the accepted handoffs of a team ticket, role by role in
  dependency order, onto ``feature/team-<ID>-integration`` from the contract's starting commit, in a temporary
  worktree beside the main checkout. A conflict aborts the pick and sends the contract back to Draft for the
  architect (BR-F25-26); a clean run runs the contract's checks and records a candidate or a rejected one. It
  merges, pushes and resolves nothing. The record is ``<git common dir>/erp/<ID>/team/integration.json``.
- ``adopt`` gives a task the files it needs that no task of ``PLAN.md`` owns (LV-P0-02): ``ticket-run.js`` runs it
  for a task blocked by such a file, then retries the task once, instead of stopping for a plan change. Each file is
  appended to the task's ``files`` and written in 📝 Events; a file another task owns or another open ticket holds is
  listed under ``refused``, and a derived file under ``derived``. A guard test no task owns (a file of
  ``tests/convention/``, or a test that walks the whole source tree) is refused with ``guard`` true: it is never
  given to a fixer, and the workflow stops the run (TKT-19). A README is given with its folder's graph files, or
  refused when one of them is (TKT-29, L-92). The plan is checked right after, as ``check_plan.py`` does: each problem
  it did not have before is listed under ``problems``. A path that names no file or folder of the repository is never
  a guard test; with ``--present-only`` it is not given either, but listed under ``absent``: the workflow then sends
  the failing test the blocked task's problem names to the task that owns it (TKT-19, T3.28).
- ``unchanged`` tells which of the files a worker blamed the ticket left as its base has them (TKT-19, L-135): in
  ``HEAD`` of the home, with no change there, staged or not, the same on ``origin/develop`` when it is known, none of
  the ticket's own files and in no pending hand-off. It prints ``unchanged`` and ``changed``, and exits 1 when none is
  unchanged. ``ticket-run.js`` runs it before ``adopt``: a file unchanged whose named check passes in the home is not
  given, and the worker is retried, told that the failure is in its own files.
- ``track`` adds files the coordinator (the person's session, never a worker) changed in the home outside the plan,
  such as a backlog line in ``pyproject.toml``, to the ticket's own files, so that ``diff``, ``changes``, the
  verifier's clean tree and ``finish`` include them (TKT-5, TKT-19). It refuses a path that names no file, a worker
  worktree, a ticket not prepared, and a file another open ticket holds (its folder, its tasks' files or its plan's,
  as the start rule's file lock, TKT-16), and then adds nothing. Run again, it adds nothing twice.
- ``changes`` writes the table of changed files and line ranges between ``<!-- changes -->`` markers of
  ``EXPLAIN.md`` (TKT-14), leaving out the ticket's own folder. Every file and every line range in it is a link; a
  generated file (a lock file) gets one link and ``🔄 generated``, a README graph is left out as ``finish`` leaves it
  out of the commit (TKT-29), and a cell stops at 20 links.
- ``docs`` checks ``EXPLAIN.md`` and ``IMPLEMENTATION.md`` (TKT-14): the changes table is up to date, no placeholder
  is left, every file and line mentioned is a clickable relative link, and every link resolves (the file exists, the
  line ``#L<n>`` or range ``#L<a>-L<b>`` is inside it, and a ``path:42`` link text matches its ``#L42``). It prints one
  problem per line, and nothing when all is well. ``finish`` refuses to commit while it finds a problem.
- ``follow-develop`` moves the shared branch to ``origin/develop`` while tickets run, when ``develop`` already holds
  every commit of the branch (the tickets committed on it are merged): a harness fix merged on ``develop`` then reaches
  the running tickets. Their uncommitted work stays: a file only ``develop`` changed is updated, a file both changed
  gets a three-way merge, and nothing changes at all when one of them conflicts (TKT-5, TKT-16). A file already
  merged with ``develop`` by hand is named with ``--resolved <file>`` (repeatable): it keeps its working copy instead
  of conflicting, unless it still holds a conflict marker. With ``--mark-readmes`` (also on ``prepare``, which moves an
  own worktree), when the only files that still conflict are READMEs, nothing moves: each gets its three-way merge
  with conflict markers (``ticket``, ``base``, ``develop``) in its working copy, they are listed under ``readmes``,
  and the command exits 3. Once their markers are resolved, ``--resolved`` names them. A conflict in any other file
  changes nothing and exits 1, as without it (L-126). The person's uncommitted change of a file no running ticket
  owns is never discarded (L-179): a generated file of theirs, such as a README graph drawn again by hand, keeps its
  working copy instead of ``develop``'s (``person_kept_over_develop``), every such file that stays is listed under
  ``person_kept`` and on stderr, and one that conflicts refuses the move, named as theirs.
- ``refresh`` moves the shared branch to ``origin/develop`` even when it holds commits of its own (a finished ticket
  awaiting its merge): those commits are replayed on ``origin/develop``, with their message and author, in a temporary
  worktree, a generated file that conflicts is regenerated, and any other conflict changes nothing. A file a replayed
  commit conflicts on is merged by hand in the ticket's home: write it there as it must read on top of
  ``origin/develop``, with no conflict marker, then run ``refresh`` again with ``--merged <file>`` (repeatable, L-114),
  and its working copy is the file of the rebuilt commit, with no merge commit; a conflicting file not named still
  refuses, its message naming every ``--merged`` to give. A ``--merged`` or ``--resolved`` copy that drops a line
  ``develop`` added since the branch's base is refused, with nothing changed and its first lost lines named (L-146):
  merge them in, then run again. The uncommitted work of the running tickets stays, as for
  ``follow-develop``, and ``--resolved <file>`` keeps a file's working copy.
  It pushes nothing. It prints ``moved``, ``rebuilt`` and ``dropped``, and changes nothing when the branch is up to date.
  With ``--push``, run in the main checkout on ``feature/tickets`` or in the ticket's own home on ``feature/<ID>``, it
  then pushes the rebuilt branch to its open pull request, which GitHub's update could not bring up to date (a
  conflict, L-105): only with ``--force-with-lease`` on the head the remote had when it was last fetched, never to
  ``develop`` or ``master``, and prints what it pushed under ``push`` (``old``, ``new``, ``pull_request``). It refuses,
  before changing anything, another branch, a branch never pushed and one with no open pull request; it refuses to push
  a branch that lacks a commit of its published head or the ticket's commit, and a remote branch that moved since the
  fetch. Run again, it pushes nothing. Fetch first, so that ``origin/develop`` and the published head are known.
- ``finish`` makes the one commit on ``feature/<ID>``. With a remote ``origin``, it rebuilds the branch on
  ``origin/develop`` when ``develop`` moved (its own commits replayed, as ``refresh`` does), then
  pushes the branch and opens its pull request to ``develop`` (``Closes #n``,
  label ``automerge``): GitHub merges it once CI passes (TKT-15). An open pull request is updated through the REST
  API, never ``gh pr edit``, whose GraphQL query fails on the deprecated Projects (classic) (L-30, L-36). Without a
  remote, it merges the branch into ``develop`` in the main checkout with ``--no-ff``. Once the commit is pushed or
  merged, it removes the state whatever the pull request step did: a failed pull request step is reported under
  ``pull_request_error`` and in the exit code, for the person to finish by hand. The home stays until
  ``tickets.py prune`` finds the branch merged. With ``--mark-readmes``, when the only files of the running tickets'
  work that conflict with ``origin/develop`` are READMEs, it commits and pushes nothing: each gets its three-way merge
  with conflict markers, as for ``follow-develop``, they are listed under ``readmes`` and it exits 3; once both sides
  are kept in each, ``finish --resolved <file>`` keeps their working copies and finishes (L-139). When the ticket changed a ``pyproject.toml`` or a ``package.json``
  (or the lock itself), the commit holds ``uv.lock`` and ``pnpm-lock.yaml`` rebuilt (``uv lock``, ``pnpm install
  --lockfile-only``) in a clean tree of ``HEAD`` with the ticket's own files only, never the shared checkout's lock,
  which holds every running ticket's changes; that working copy is left as it is. A missing ``uv`` or ``pnpm`` leaves
  the lock as it is, with a note.
- ``fixup`` fixes a finished ticket whose pull request is open and red (L-70): run in the main checkout on
  ``feature/tickets``, it commits only the ``--path`` files, as a second commit of the ticket (``<ID>: <subject>``),
  and pushes it to the same pull request. It refuses a ticket with no commit that ``develop`` lacks, a branch with no
  open pull request, a file another open ticket holds, and paths with no change, and then commits nothing.

Each command prints JSON (or the diff or table asked for) on stdout, and a failure on stderr with exit code 1;
``prepare``, ``follow-develop`` and ``finish`` exit 3 when ``--mark-readmes`` wrote READMEs with their conflict markers.
"""  # noqa: E501
    COMMANDS: ClassVar[Tuple[str, ...]] = (
        "prepare",
        "home",
        "status",
        "start",
        "handoff",
        "integrate",
        "integrate-team",
        "track",
        "diff",
        "changes",
        "docs",
        "finish",
        "follow-develop",
        "refresh",
        "fixup",
        "adopt",
        "unchanged",
    )
    README_CONFLICT: ClassVar[int] = 3
    README_RERUNS: ClassVar[Dict[str, str]] = {
        "prepare": "follow-develop",
        "follow-develop": "follow-develop",
        "finish": "finish --mark-readmes",
    }

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command and the classes that do its work.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.notes: List[str] = []
        self.git = TicketGit()
        self.trees = GitTrees(self.git)
        self.states = TicketStates(self.git)
        self.homes = TicketHomes(self.git)
        self.shared = SharedBranch(self.git, self.trees, self.states, self.homes)
        self.own_home = OwnHome(self.shared)
        self.rebuild = BranchRebuild(self.notes, self.git, self.trees, self.states, self.homes, shared=self.shared)
        self.reads = TicketReads(self.git, self.trees, self.states, self.homes)
        self.worker = WorkerTree(self.git, self.trees, self.states, self.homes)
        self.integrator = TicketIntegrator(self.notes, self.git, self.trees, self.states, self.homes)
        self.tracker = TicketTracker(self.git, self.states, self.homes)
        self.table = ChangesTable(self.git, self.trees, self.states, self.homes)
        self.documents = TicketDocuments(self.table)
        self.finisher = TicketFinisher(
            self.notes,
            self.git,
            self.trees,
            self.states,
            self.homes,
            table=self.table,
            documents=self.documents,
            integrator=self.integrator,
            rebuild=self.rebuild,
        )
        self.team = TeamIntegrator()

    ############################
    # Internal Helpers Methods #
    ############################

    def _parser(self) -> argparse.ArgumentParser:
        """Return the parser of the command line.

        Returns:
            argparse.ArgumentParser: The parser, one sub-command per command.
        """
        self.logger.debug("Parser.")
        root = argparse.ArgumentParser(description=self.USAGE, formatter_class=argparse.RawDescriptionHelpFormatter)
        commands = root.add_subparsers(dest="command", required=True)
        for name in self.COMMANDS:
            command = commands.add_parser(name)
            command.add_argument("--ticket", required=True)
            if name in ("handoff", "integrate"):
                command.add_argument("--task", action="append", required=True)
            if name == "integrate":
                command.add_argument("--resolved", action="store_true")
            if name in ("follow-develop", "refresh", "finish"):
                command.add_argument("--resolved", action="append", default=[])
            if name in ("follow-develop", "prepare", "finish"):
                command.add_argument("--mark-readmes", action="store_true")
            if name == "refresh":
                command.add_argument("--push", action="store_true")
                command.add_argument("--merged", action="append", default=[])
            if name in ("status", "prepare"):
                command.add_argument("--brief", action="store_true")
            if name in ("track", "adopt", "unchanged"):
                command.add_argument("--path", action="append", required=True)
            if name == "adopt":
                command.add_argument("--task", required=True)
                command.add_argument("--present-only", action="store_true")
            if name == "integrate-team":
                command.add_argument("--contract", required=True)
                command.add_argument("--handoff", action="append", required=True)
            if name == "diff":
                command.add_argument("--from", dest="from_tree")
                command.add_argument("--name-only", action="store_true")
            if name == "finish":
                command.add_argument("--no-pull-request", action="store_true")
            if name == "fixup":
                command.add_argument("--subject", required=True)
                command.add_argument("--path", action="append", required=True)
            if name == "changes":
                mode = command.add_mutually_exclusive_group()
                mode.add_argument("--write", action="store_true")
                mode.add_argument("--check", action="store_true")
        return root

    def _shown(self, output: JsonTypes.Object, brief: bool) -> JsonTypes.Object:
        """Return the output of ``status`` or ``prepare``, with the number of the ticket's own files when brief.

        Args:
            output (JsonTypes.Object): The output, with its list ``paths``.
            brief (bool): Whether to print ``path_count`` instead of the list.

        Returns:
            JsonTypes.Object: The output to print.
        """
        if not brief:
            return output
        paths = output.get(TicketStates.PATHS_KEY)
        shown = {key: value for key, value in output.items() if key != TicketStates.PATHS_KEY}
        shown["path_count"] = len(paths) if isinstance(paths, list) else 0
        self.logger.debug("Left out the %d own files of the output.", shown["path_count"])
        return shown

    def _integrate_team(
        self, top: Path, ticket: str, contract: Path, handoffs: List[Path]
    ) -> Tuple[JsonTypes.Object, int]:
        """Integrate the accepted handoffs of a team ticket, through the team integration (T1.13, UC-F25-33).

        Args:
            top (Path): The checkout the command runs in.
            ticket (str): The ticket ID.
            contract (Path): The work contract file.
            handoffs (List[Path]): The handoff files, one per role with tasks.

        Returns:
            Tuple[JsonTypes.Object, int]: The integration record, and 0 for a candidate, 1 otherwise.

        Raises:
            SETicketTreeError: When the team integration refuses the integration.
        """
        try:
            record, code = self.team.integrate(top, ticket, contract, handoffs)
        except SETeamError as error:
            self.logger.error("The team integration of %s was refused.", ticket)
            raise SETicketTreeError(str(error)) from error
        return record, code

    def _dispatch(self, args: argparse.Namespace) -> Tuple[Union[str, JsonTypes.Object], int]:
        """Run the sub-command the arguments name.

        Args:
            args (argparse.Namespace): The parsed arguments.

        Returns:
            Tuple[Union[str, JsonTypes.Object], int]: The output to print and the exit code.

        Raises:
            SETicketTreeError: When the sub-command cannot do what it was asked.
        """
        self.logger.debug("Dispatch.")
        top = self.git.top_of(Path.cwd())
        ticket = str(args.ticket)
        match args.command:
            case "prepare":
                return self._shown(self.own_home.prepare(top, ticket, args.mark_readmes), args.brief), 0
            case "follow-develop":
                home = self.homes.home_of(top, ticket)
                return self.shared.follow_develop(home, args.resolved, args.mark_readmes), 0
            case "refresh":
                push = ticket if args.push else None
                home = self.homes.home_of(top, ticket)
                return self.rebuild.refresh(home, args.resolved, push, args.merged), 0
            case "home":
                return {"home": str(self.homes.home_of(top, ticket))}, 0
            case "status":
                return self._shown(self.reads.status(top, ticket), args.brief), 0
            case "start":
                return self.worker.start_worker(top, ticket), 0
            case "handoff":
                return self.worker.hand_off(top, ticket, args.task[-1]), 0
            case "integrate":
                return self.integrator.integrate(top, ticket, args.task, args.resolved)
            case "integrate-team":
                handoffs = [Path(path).resolve() for path in args.handoff]
                return self._integrate_team(top, ticket, Path(args.contract).resolve(), handoffs)
            case "track":
                return self.tracker.track(top, ticket, args.path), 0
            case "adopt":
                return self.integrator.adopt(top, ticket, args.task, args.path, args.present_only), 0
            case "unchanged":
                return self.reads.unchanged(top, ticket, args.path)
            case "diff":
                return self.reads.diff(top, ticket, args.from_tree, args.name_only), 0
            case "changes":
                mode = self.table.WRITE if args.write else self.table.CHECK if args.check else self.table.PRINT
                return self.table.changes(top, ticket, mode)
            case "docs":
                return self.documents.documents(top, ticket)
            case "fixup":
                return self.finisher.fixup(top, ticket, args.subject, args.path), 0
            case _:
                return (
                    self.finisher.finish(top, ticket, not args.no_pull_request, args.resolved, args.mark_readmes),
                    0,
                )

    def _readme_conflict(self, command: str, ticket: str, output: Union[str, JsonTypes.Object]) -> bool:
        """Tell whether a command of ``README_RERUNS`` wrote READMEs with their conflict markers, and say so.

        Args:
            command (str): The sub-command that ran.
            ticket (str): The ticket ID.
            output (Union[str, JsonTypes.Object]): What it returned.

        Returns:
            bool: ``True`` when it listed READMEs to merge, whose names and next step it printed on stderr.
        """
        readmes = output.get(SharedBranch.READMES_KEY) if isinstance(output, dict) else None
        rerun = self.README_RERUNS.get(command)
        if rerun is None or not isinstance(readmes, list) or not readmes:
            return False
        names = " ".join(str(name) for name in readmes)
        resolved = " ".join(f"--resolved {name}" for name in readmes)
        self.logger.info("%s stopped on %d READMEs to merge.", command, len(readmes))
        print(
            f"❌ develop and the ticket both changed these READMEs, written with their conflict markers: {names}. "  # noqa: E501
            f"Keep both sides in each, then run ticket_tree.py {rerun} --ticket {ticket} {resolved}.",
            file=sys.stderr,
        )
        return True

    def _print_person_files(self, output: Union[str, JsonTypes.Object]) -> None:
        """Print the person's uncommitted files a move kept, those of no running ticket (L-179).

        Args:
            output (Union[str, JsonTypes.Object]): What the command returned.
        """
        if not isinstance(output, dict):
            return
        kept = output.get(SharedBranch.PERSON_KEY)
        over = output.get(SharedBranch.PERSON_OVER_KEY)
        if isinstance(kept, list) and kept:
            self.logger.debug("A move kept %d files of the person.", len(kept))
            print(
                f"ℹ️ Kept your uncommitted files, which belong to no running ticket: {' '.join(map(str, kept))}.",
                file=sys.stderr,
            )
        if isinstance(over, list) and over:
            print(
                f"⚠️ Kept your copy of these generated files instead of develop's: {' '.join(map(str, over))}. "  # noqa: E501
                f"Draw or write them again on top of develop, or check them out from it, as you choose.",
                file=sys.stderr,
            )

    def _print_notes(self) -> None:
        """Print the notes the classes reported, in the order they arose, and forget them."""
        self.logger.debug("Print notes.")
        for note in self.notes:
            print(note, file=sys.stderr)
        self.notes.clear()

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Run one sub-command and print its result.

        Args:
            argv (List[str]): ``<command> --ticket <ID> [options]``.

        Returns:
            int: 0 when done, 1 on a failure or a conflict, 2 on a ticket ID of the wrong shape, 3 when
            ``--mark-readmes`` wrote READMEs with their conflict markers (``prepare``, ``follow-develop``, ``finish``).
        """
        args = self._parser().parse_args(argv)
        if not self.states.TICKET_PATTERN.match(args.ticket):
            self.logger.info("Refused the ticket ID %r.", args.ticket)
            print(f"Invalid ticket: {args.ticket!r}. Must look like T0.07.", file=sys.stderr)
            return 2
        try:
            output, code = self._dispatch(args)
        except SETicketTreeError as error:
            self._print_notes()
            self.logger.info("%s stopped: %s", args.command, type(error).__name__)
            print(f"❌ {error}", file=sys.stderr)
            return 1
        self._print_notes()
        self._print_person_files(output)
        if self._readme_conflict(args.command, args.ticket, output):
            code = self.README_CONFLICT
        if (
            args.command in ("finish", "fixup", "refresh")
            and isinstance(output, dict)
            and output.get(TicketPublisher.PULL_REQUEST_ERROR)
        ):
            print(f"❌ Committed and pushed, but {output[TicketPublisher.PULL_REQUEST_ERROR]}", file=sys.stderr)
            code = 1
        text = output if isinstance(output, str) else json.dumps(output)
        if text:
            print(text)
        self.logger.debug("%s ended with exit code %d.", args.command, code)
        return code
