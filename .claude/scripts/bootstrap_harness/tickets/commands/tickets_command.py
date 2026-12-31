from __future__ import annotations

# Standard library imports
import argparse
import json
import sys
import time
from dataclasses import asdict
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.github.board.merges.merge_follower import MergeFollower
from bootstrap_harness.github.branches.sync.branch_sync import BranchSync
from bootstrap_harness.reports.progress.report.progress_report import ProgressReport
from bootstrap_harness.tickets.claims.claim_rule import ClaimRule
from bootstrap_harness.tickets.cleanup.branch_verdicts import BranchVerdicts
from bootstrap_harness.tickets.cleanup.ticket_pruner import TicketPruner
from bootstrap_harness.tickets.group.group_report import GroupReport
from bootstrap_harness.tickets.group.models.exceptions import SETicketGroupError
from bootstrap_harness.tickets.group.plan_approvals import PlanApprovals
from bootstrap_harness.tickets.group.ticket_groups import TicketGroups
from bootstrap_harness.tickets.start.refusal.start_refusals import StartRefusals
from bootstrap_harness.tickets.start.start_rule import StartRule
from bootstrap_harness.tickets.start.ticket_plans import TicketPlans


class TicketsCommand(HarnessCommand):
    """The command ``tickets.py``: several roadmap tickets at once in the main checkout, alone or as a group (TKT-16).

    Attributes:
        DESCRIPTION (str): The description of the command line, as ``--help`` prints it.
        HOOKS_PATH (str): The folder of the GitFlow git hooks.
        GIT_CONFIG (Dict[str, str]): The git settings ``setup`` gives the clone.
        DEFAULT_EVERY_S (int): The seconds between two reports of ``watch``.
        notes (List[str]): The notes for the person, printed on stderr as they arise.
        plans (TicketPlans): Reads the tickets' documents.
        rule (StartRule): The start rule, with the graph, the ledger and the definition of done.
        groups (TicketGroups): The groups and the state of their tickets.
        report (GroupReport): The icons and labels of the states, and the lines of ``resolve``.
        approvals (PlanApprovals): The approval of a group's plans.
        pruner (TicketPruner): The cleanup of the worktrees and of ``develop``.
        branches (BranchVerdicts): The verdicts of the branches (TKT-25).
        syncer (BranchSync): The sync of the local branches with ``origin/develop`` (TKT-25).
        merges (MergeFollower): Starts the sync of the board after a merge (TKT-17).
        claims (ClaimRule): The verified assignee of a ticket, read and written on the tracker (TKT-36).
        refusals (StartRefusals): Records why the start rule held an approved ticket (TKT-30).
        logger (Logger): Logger instance.

    Notes:
        Run several roadmap tickets at once in the main checkout, alone or as a group of issues (TKT-16, TKT-20).

        Usage, from the main checkout:
            python3 .claude/scripts/tickets/tickets.py check --ticket T0.10 [--force]     (prints nothing when it may
            start)
            python3 .claude/scripts/tickets/tickets.py list
            python3 .claude/scripts/tickets/tickets.py resolve [--json] <refs>
            python3 .claude/scripts/tickets/tickets.py approve <refs>                      (the person's approval of
            plans)
            python3 .claude/scripts/tickets/tickets.py next [--json] <refs>
            python3 .claude/scripts/tickets/tickets.py watch <refs> [--every 120] [--once]
            python3 .claude/scripts/tickets/tickets.py branches
            python3 .claude/scripts/tickets/tickets.py prune [--dry-run]
            python3 .claude/scripts/tickets/tickets.py sync [--dry-run]
            python3 .claude/scripts/tickets/tickets.py claim --ticket T0.10 [--yes]
            python3 .claude/scripts/tickets/tickets.py setup

        Every running ticket shares the main checkout and the branch ``feature/tickets``; its files live in
        ``docs/tickets/<ID>/`` and its state in ``.git/erp/<ID>/``. A ticket started before TKT-16 shared the checkout
        keeps its own worktree on ``feature/<ID>`` until ``prune`` removes it once merged.

        - ``check`` applies the start rule (TKT-16) and prints one problem per line: a prerequisite of
          ``docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json`` that is not done (merged on
          ``origin/develop``,
          or committed on ``feature/tickets`` with its pull request open), an open ticket that changes one of the same
          areas (a service, a front end, a shared package, an infrastructure folder: see ``AreaResolver``), a ticket
          open
          or committed and not merged yet whose plan changes one of the files of this ticket's plan (file lock: the
          ``files`` of the tasks of the json block of ``PLAN.md``, such as ``uv.lock``, which areas do not cover, and
          the
          lock file that a ``pyproject.toml``, a ``package.json`` or a package folder of the plan changes with it), or a
          ticket that follows an external item (its ``field`` entry: a partner, a real company, a certification) before
          that item has happened. It exits 1 when it prints anything, unless ``--force``. A ticket already done or
          finished prints why and exits 1. ``done --ticket <ID>`` prints why a ticket needs no more work and exits 0, or
          exits 1 when it still has work.
          Each reason that holds an approved ticket, from ``check`` or from ``next``, is written once as a
          ``Start held:`` event of the ticket (``StartRefusals``, TKT-30); ``--force`` records nothing.
        - ``list`` prints the open tickets, the files each owns and its areas.
        - **Groups** (TKT-20). ``<refs>`` are issue numbers (``#12``: a ticket, or an epic or a phase with every ticket
          under it, through the sub-issues of ``.claude/github.json``), ticket IDs (``T0.10``), epic IDs (``E0.4``) or
          phase IDs (``P1``), separated by spaces. Merged tickets are left out; the rest are ordered by their
          prerequisites. An unknown reference prints why on stderr and exits 1.

          - ``resolve`` prints each ticket with its state, the prerequisites it waits for and whether it may start now.
          - ``approve`` approves, for the person, every plan of the group that awaits approval and passes
            ``check_plan.py``: ``**Plan:** 🟢 Approved``, an event in ``PROGRESS.md``, the card moved. It prints one
            line per ticket and exits 1 on a missing, failing or being-written plan. It takes a stopped ticket's
            changed plan, which its next run resumes with, unless its run is live. The PreToolUse hook asks the
            person before Claude runs it.
          - ``next`` prints the approved tickets of the group that may start now, never two that change the same area or
            the same file of their plans.
          - ``watch`` prints the progress report of the group every ``--every`` seconds (TKT-9, ``ProgressReport``: the
            milestone, the waiting tickets, the live runs, the worktrees and pull requests, the machine, the time each
            running ticket has run), with a ``▶️ CAN START <ID>`` line for each ticket that may start, and ends when the
            group is merged or waits for the person. A ticket whose
            ``ticket-plan`` workflow still runs is 🛠️ plan being written, read from the workflows' journals, and
            keeps the
            watch going while ``/issue-plan`` plans the group. After each report, when a merged ticket is not on the
            board yet, it starts ``board.py sync`` in the background and prints one 📌 line (``MergeFollower``).
        - ``branches`` gives every branch, local and on GitHub, its verdict against ``origin/develop`` (TKT-25): 🔒
          protected (``master`` changes only through a release pull request), 🔄 open, 🧹 merged, integrated or
          superseded
          (delete, never rebase), 🌱 live (the only ones to rebase). See ``bootstrap_harness.github.branches``.
        - ``prune`` removes the merged legacy worktrees and their empty folder, brings ``develop`` up to date, puts the
          main checkout back on ``develop`` once no ticket is open and ``feature/tickets`` is merged, then deletes
          every 🧹
          branch (locally and on GitHub), its worktree and the leftover ticket folders, after writing them all,
          uncommitted work included, to a bundle in ``.git/erp/backups/`` (TKT-25). ``--dry-run`` only says what it
          would
          delete.
        - ``sync``, from the main checkout only and one at a time (``<git common dir>/erp/locks/sync.lock``), fetches
          ``origin`` with ``--prune``, deletes every 🧹 local branch, its worktree and the leftover ticket folders after
          the same backup as ``prune``, then rebases every 🌱 live local branch onto ``origin/develop``: in its clean
          worktree, or in a temporary one beside the main checkout. A branch in a worktree with uncommitted changes,
          the branch of the main checkout and a rebase that conflicts (aborted) are left, each with a line. Then it
          fast-forwards the main checkout's ``feature/tickets`` to ``origin/develop`` when it has no commit of its own
          and no uncommitted or untracked file of it changed upstream, every such file kept (``CheckoutFollower``). It
          never pushes, never rebases ``feature/tickets`` and never touches ``develop`` or ``master``. The
          ``SessionStart`` hook ``.claude/hooks/session/sync_branches.py`` starts it in the background at every
          session start.
          ``--dry-run`` changes nothing. See ``BranchSync``. It then starts the sync of the board, as ``watch`` does,
          for the tickets merged while no watch ran.
        - ``claim`` prints one line on the assignee of a ticket on the tracker (TKT-36): it exits 0 only when the
          verified account (``gh api user``, never git config) is the ticket's assignee, and 1 otherwise. An
          unassigned ticket is assigned to that account only with ``--yes``, which the person gives in the chat; a
          ticket assigned to someone else is never taken over. See ``ClaimRule``.
        - ``setup`` turns on the GitFlow git hooks of ``.githooks/`` for this clone (TKT-15).
    """

    DESCRIPTION: ClassVar[str] = (
        "Run several roadmap tickets at once in the main checkout, alone or as a group of issues (TKT-16, TKT-20)."
    )
    HOOKS_PATH: ClassVar[str] = ".githooks"
    GIT_CONFIG: ClassVar[Dict[str, str]] = {
        "core.hooksPath": HOOKS_PATH,
        "push.autoSetupRemote": "true",
        "fetch.prune": "true",
    }
    DEFAULT_EVERY_S: ClassVar[int] = 120

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.notes: List[str] = []
        self.plans = TicketPlans(notes=self.notes)
        self.rule = StartRule(plans=self.plans)
        self.groups = TicketGroups(self.rule, notes=self.notes)
        self.report = GroupReport(self.groups)
        self.approvals = PlanApprovals(self.groups)
        self.pruner = TicketPruner(self.rule.ledger)
        self.branches = BranchVerdicts(self.rule.done)
        self.syncer = BranchSync(self.branches)
        self.merges = MergeFollower(self.rule.done)
        self.claims = ClaimRule()
        self.refusals = StartRefusals()

    ############################
    # Internal Helpers Methods #
    ############################

    def _parser(self) -> argparse.ArgumentParser:
        """Return the parser of the command line and its sub-commands.

        Returns:
            argparse.ArgumentParser: The parser.
        """
        self.logger.debug("Parser.")
        parser = argparse.ArgumentParser(description=self.DESCRIPTION)
        sub = parser.add_subparsers(dest="command", required=True)
        sub.add_parser("done").add_argument("--ticket", required=True)
        check = sub.add_parser("check")
        check.add_argument("--ticket", required=True)
        check.add_argument("--force", action="store_true")
        check.add_argument("--gate", action="store_true")
        for name in ("resolve", "next"):
            group = sub.add_parser(name)
            group.add_argument("--json", action="store_true")
            group.add_argument("refs", nargs="+")
        sub.add_parser("approve").add_argument("refs", nargs="+")
        watch = sub.add_parser("watch")
        watch.add_argument("refs", nargs="+")
        watch.add_argument("--every", type=int, default=self.DEFAULT_EVERY_S)
        watch.add_argument("--once", action="store_true")
        claim = sub.add_parser("claim")
        claim.add_argument("--ticket", required=True)
        claim.add_argument("--yes", action="store_true")
        for name in ("list", "branches", "setup"):
            sub.add_parser(name)
        for name in ("prune", "sync"):
            sub.add_parser(name).add_argument("--dry-run", action="store_true")
        return parser

    def _flush_notes(self) -> None:
        """Print the notes that arose since the last call on stderr, in order."""
        self.logger.debug("Flush notes.")
        for note in self.notes:
            print(note, file=sys.stderr)
        self.notes.clear()

    def _record_holds(self, main: Path, ticket: str, problems: List[str]) -> None:
        """Record why the start rule holds a ticket, in the checkout that holds its documents.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket.
            problems (List[str]): Why it may not start.
        """
        home = self.rule.ledger.open_tickets(main).get(ticket, main)
        self.refusals.record(main, home, ticket, problems)
        self.logger.debug("%s is held for %d reasons.", ticket, len(problems))

    def _check(self, main: Path, ticket: str, force: bool, from_gate: bool) -> int:
        """Apply the start rule to one ticket and print its problems.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket.
            force (bool): Whether the ticket starts despite its problems.
            from_gate (bool): Whether the gate of a run of the ticket asks.

        Returns:
            int: 0 when the ticket may start (or ``force``) and no other run of it is live, else 1.
        """
        self.logger.debug("Check: main %s, ticket %s.", main, ticket)
        reason = self.rule.done.finished_reason(main, ticket)
        if reason:
            print(reason)
            return 1
        live = self.rule.live_run_problems(main, ticket, from_gate)
        found = self.rule.problems(main, ticket)
        for problem in live + found:
            print(problem)
        self._record_holds(main, ticket, live if force else live + found)
        return 1 if live or (found and not force) else 0

    def _claim(self, main: Path, ticket: str, confirmed: bool) -> int:
        """Claim one ticket for the verified account and print the outcome on one line (TKT-36).

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket.
            confirmed (bool): Whether the person confirmed the assignment in the chat.

        Returns:
            int: 0 when the ticket is assigned to the verified account, else 1.
        """
        self.logger.debug("Claim: main %s, ticket %s.", main, ticket)
        claim = self.claims.claim(main, ticket, confirmed)
        print(self.claims.message(claim, confirmed))
        return 0 if claim.may_start else 1

    def _resolve(self, main: Path, refs: List[str], as_json: bool) -> None:
        """Print each ticket of a group with its state.

        Args:
            main (Path): The main checkout.
            refs (List[str]): The references of the group.
            as_json (bool): Whether to print the rows as JSON.
        """
        self.logger.debug("Resolve: main %s, %d refs.", main, len(refs))
        found = self.groups.rows(main, self.groups.resolve(main, refs))
        self._flush_notes()
        if as_json:
            print(json.dumps([asdict(row) for row in found], ensure_ascii=False))
        elif not found:
            print(f"🏁 Every ticket of {' '.join(refs)} is merged or closed: nothing to do.")
        else:
            for line in self.report.row_lines(found):
                print(line)

    def _next(self, main: Path, refs: List[str], as_json: bool) -> None:
        """Print the approved tickets of a group that may start now, never two on the same area or files.

        Args:
            main (Path): The main checkout.
            refs (List[str]): The references of the group.
            as_json (bool): Whether to print them as JSON.
        """
        self.logger.debug("Next: main %s, %d refs.", main, len(refs))
        rows = self.groups.rows(main, self.groups.resolve(main, refs))
        for row in rows:
            if row.problems:
                self._record_holds(main, row.ticket, row.problems)
        startable = [row.ticket for row in rows if row.can_start]
        self._flush_notes()
        print(json.dumps(startable)) if as_json else print("\n".join(startable))

    def _approve(self, main: Path, refs: List[str]) -> int:
        """Approve the plans of a group and print one line per ticket (TKT-20).

        Args:
            main (Path): The main checkout.
            refs (List[str]): The references of the group.

        Returns:
            int: 0, or 1 when a plan is missing, fails its check or is being written, or a stopped run is live.
        """
        self.logger.debug("Approve: main %s, %d refs.", main, len(refs))
        lines, code = self.approvals.approve_group(main, self.groups.resolve(main, refs))
        self._flush_notes()
        print("\n".join(lines))
        return code

    def _watch(self, main: Path, refs: List[str], every_s: int, once: bool) -> int:
        """Print the progress report of a group every ``every_s`` seconds, until it is merged or waits for the person.

        Args:
            main (Path): The main checkout.
            refs (List[str]): The references of the group.
            every_s (int): The seconds between two reports.
            once (bool): Whether to print one report only.

        Returns:
            int: 0.

        Notes:
            The report is the one template of ``ProgressReport`` (TKT-9), the same as ``progress.py watch``. The
            references are checked once first, so that an unknown one ends the command instead of a ⚠️ line. The report
            fetches ``develop``, so the merges are followed right after it, its last one included.
        """
        self.logger.debug("Watch: main %s, %d refs.", main, len(refs))
        self.groups.members(main, refs)
        report = ProgressReport(main, self.groups, self.report, logger=self.logger)
        while True:
            snapshot = report.render(main, refs)
            self._flush_notes()
            print(snapshot.text, flush=True)
            self._follow_merges(main)
            if once or snapshot.group_ended:
                return 0
            time.sleep(every_s)

    def _follow_merges(self, main: Path) -> None:
        """Start the sync of the board when a merged ticket is missing from it, and say so on one line (TKT-17).

        Args:
            main (Path): The main checkout.
        """
        self.logger.debug("Follow merges: main %s.", main)
        line = self.merges.follow(main)
        if line is not None:
            print(f"\n{line}", flush=True)

    def _list(self, main: Path) -> None:
        """Print the open tickets with the files each owns and its areas.

        Args:
            main (Path): The main checkout.
        """
        self.logger.debug("List: main %s.", main)
        ledger = self.rule.ledger
        running = ledger.open_tickets(main)
        if not running:
            print("No open ticket. Start one with /ticket-plan <ID> or a group with /issue-plan <refs>.")
            return
        tickets = self.rule.graph_file.graph(main)
        print(f"🎫 {len(running)} open ticket(s) on {ledger.git.command(main, 'branch', '--show-current')[1]}")
        for ticket, home in running.items():
            owned = (
                len(ledger.states.ticket_paths(ledger.states.load_state(main, ticket), ticket)) if home == main else 0
            )
            files = f"{owned} files" if home == main else f"own worktree {home} (before TKT-16)"
            area = ", ".join(sorted(self.rule.graph_file.area_of(tickets, ticket)))
            title = self.plans.title_of(main, ticket)
            self._flush_notes()
            print(f"  🔄 {ticket}  {title[:60]} · 📄 {files} · 🗂️ {area}")

    def _prune(self, main: Path, dry_run: bool) -> None:
        """Clean the merged worktrees, ``develop`` and the main checkout, then every 🧹 branch, after a backup (TKT-25).

        Args:
            main (Path): The main checkout.
            dry_run (bool): Whether only to say what would be deleted.
        """
        self.logger.debug("Prune: main %s.", main)
        if not dry_run:
            for line in self.pruner.prune(main):
                print(line)
        self.branches.clean(main, self.branches.verdicts(main, fetch=True)[1], dry_run)

    def _setup(self, main: Path) -> None:
        """Turn on the GitFlow hooks of ``.githooks/`` and the git settings of the clone.

        Args:
            main (Path): The main checkout.
        """
        self.logger.debug("Setup: main %s.", main)
        for name, value in self.GIT_CONFIG.items():
            self.rule.ledger.git.command(main, "config", name, value)
        print(f"🪝 GitFlow hooks on ({self.HOOKS_PATH}/), push sets its upstream, fetch prunes deleted branches")

    def _run(self, top: Path, main: Path, args: argparse.Namespace) -> int:
        """Run the sub-command parsed.

        Args:
            top (Path): The checkout the command runs in.
            main (Path): The main checkout.
            args (argparse.Namespace): The parsed command line.

        Returns:
            int: The exit code of the sub-command.
        """
        self.logger.debug("Run: main %s.", main)
        match args.command:
            case "done":
                reason = self.rule.done.finished_reason(main, args.ticket)
                if reason:
                    print(reason)
                return 0 if reason else 1
            case "check":
                return self._check(main, args.ticket, args.force, args.gate)
            case "claim":
                return self._claim(main, args.ticket, args.yes)
            case "resolve":
                self._resolve(main, args.refs, args.json)
            case "next":
                self._next(main, args.refs, args.json)
            case "approve":
                return self._approve(main, args.refs)
            case "watch":
                return self._watch(main, args.refs, args.every, args.once)
            case "list":
                self._list(main)
            case "branches":
                ref, verdicts = self.branches.verdicts(main, fetch=True)
                self.branches.show(verdicts, ref)
            case "prune":
                self._prune(main, args.dry_run)
            case "sync":
                code = self.syncer.sync(top, args.dry_run)
                if code == 0 and not args.dry_run:
                    self._follow_merges(main)
                return code
            case _:
                self._setup(main)
        return 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Parse the command line and run its sub-command.

        Args:
            argv (List[str]): The arguments, without the program.

        Returns:
            int: The exit code of the sub-command.
        """
        args = self._parser().parse_args(argv)
        git = self.rule.ledger.git
        top = git.top_of(Path.cwd())
        main = git.main_checkout(top)
        try:
            return self._run(top, main, args)
        except SETicketGroupError as error:
            self._flush_notes()
            self.logger.info("Refused the references %s.", " ".join(getattr(args, "refs", [])))
            print(error, file=sys.stderr)
            return 1
