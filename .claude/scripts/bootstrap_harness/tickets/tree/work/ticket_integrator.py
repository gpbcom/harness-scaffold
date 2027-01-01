from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.trees.clean_trees import CleanTrees
from bootstrap_harness.layout.derived_files import DerivedFiles
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.plan_checker import PlanChecker
from bootstrap_harness.tickets.tree.adoption.adoption_reach import AdoptionReach
from bootstrap_harness.tickets.tree.git.git_trees import GitTrees
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.models.scope_verdict import ScopeVerdict
from bootstrap_harness.tickets.tree.scope.plan_additions import PlanAdditions
from bootstrap_harness.tickets.tree.scope.task_scope import TaskScope
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates
from bootstrap_harness.tickets.tree.work.ticket_tracker import TicketTracker


class TicketIntegrator:
    """The integration of the workers' hand-offs into the ticket's home, in the order given (TKT-5, TKT-11, TKT-16).

    Attributes:
        notes (List[str]): The notes for the person, in the order they arise: the command prints them on stderr.
        git (TicketGit): Runs git.
        trees (GitTrees): Writes the trees and patches.
        states (TicketStates): Reads and writes the tickets' states.
        homes (TicketHomes): Finds the tickets' homes.
        derived (DerivedFiles): The files that belong to no ticket, written again after the hand-offs.
        scope (TaskScope): Judges the files of a hand-off that its task does not list.
        reach (AdoptionReach): What a file given inside the ticket's areas brings with it.
        additions (PlanAdditions): Records the paths added to a task in ``PLAN.md`` and in 📝 Events.
        checker (PlanChecker): Checks the plan before and after files are given to a task, as ``check_plan.py`` does.
        tracker (TicketTracker): Records the files ``adopt`` gives to a task as the ticket's own.
        clean (CleanTrees): Removes a worker's temporary folder with its worktree.
        logger (Logger): Logger instance.

    Notes:
        - The hand-offs are applied in order, and the integration stops at the first conflict, with ``.rej`` files to
          resolve by hand, then ``--resolved``. The integrated worktrees are removed and the task IDs recorded.
        - **A file that another open ticket already owns is never applied nor taken as this ticket's own** (TKT-16,
          L-34): it is listed under ``refused`` with its owner, and the rest of the hand-off is integrated.
        - **A derived file belongs to no ticket** (TKT-16, TKT-29, D576): ``backend/models/importers.yaml`` and every
          README graph (a file of a ``.graphify/`` folder) are never applied from a hand-off nor recorded as the
          ticket's own. Once every hand-off is in, the map is written again in the shared checkout from what it holds,
          and listed under ``derived``; no graph is drawn, since the graphs are drawn when the phase ends (L-144).
        - **A hand-off's file its task does not list is judged against the plan** (TKT-19): a new path under the
          task's own folders (a fixer's new module, its own files moved to a new sub-folder, or the ``__init__.py`` of
          a new folder it has a file in, L-171) is applied, appended to the task's ``files`` in ``PLAN.md`` and written
          in 📝 Events, listed under ``added``; a new file of
          another task, or a new path outside the task's folders, is never applied and is listed under ``refused``
          with its reason. Integrated again, an added path is the task's own and is added nothing twice (TKT-23).
        - **An existing file another task of the plan owns is sent to that task** (L-69): it is never applied, it is
          listed under ``sent`` with its owner, and the rest of the hand-off is integrated, so that a correct change is
          not lost with a file it should not have touched (T0.09: K16's fix and 42 snapshots of K17). The patch, kept
          in ``applied/``, still holds the owner's part for it to read.
        - **A hand-off with a new path it may not add is never half-applied** (TKT-19): when one of its paths is
          refused (either side of a rename, an addition), nothing of it is applied, its task is not recorded as
          integrated, and it is listed under ``blocked_handoffs`` with each refused or sent path in ``blocked_by``, the
          patch kept in ``refused/``. In T1.12
          K27's router was applied without the module it imports, outside K27's files, and a fixer's edits to the
          importers of ``service/agent_run/`` without the renames that made that folder: the tree no longer loaded.
        - **Each task is recorded with its definition** (TKT-11): its ``files``, ``brief``, ``done_when`` and
          ``interface`` as ``PLAN.md`` holds them, so that a change to them approved later runs it again. A path the
          harness adds to a task (a fixer's, or ``adopt``'s) is no such change.
        - **Each task is recorded as soon as it is applied** (TKT-11): the state is saved before the derived files are
          written again, which takes minutes. An integration cut off there is run again as it is: the tasks it applied
          are listed under ``unrefreshed`` in the state, so they are not applied twice, and their derived files are
          written then. In T4.14 the runner's command was cut off while a graph was redrawn: K08 was applied, recorded
          nowhere, and integrating it again refused with "No hand-off for K08".
    """

    def __init__(
        self,
        notes: List[str],
        git: Optional[TicketGit] = None,
        trees: Optional[GitTrees] = None,
        states: Optional[TicketStates] = None,
        homes: Optional[TicketHomes] = None,
        derived: Optional[DerivedFiles] = None,
        scope: Optional[TaskScope] = None,
        additions: Optional[PlanAdditions] = None,
        tracker: Optional[TicketTracker] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the integration.

        Args:
            notes (List[str]): The notes for the person, shared with the other parts of the command.
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            trees (Optional[GitTrees]): Writes the trees and patches. Defaults to new ones on ``git``.
            states (Optional[TicketStates]): Reads and writes the states. Defaults to new ones on ``git``.
            homes (Optional[TicketHomes]): Finds the homes. Defaults to new ones on ``git``.
            derived (Optional[DerivedFiles]): The files that belong to no ticket. Defaults to new ones.
            scope (Optional[TaskScope]): Judges a hand-off's files. Defaults to a new one on ``git`` and ``states``.
            additions (Optional[PlanAdditions]): Records the paths added. Defaults to a new one on ``states``.
            tracker (Optional[TicketTracker]): Records adopted files as the ticket's own. Defaults to a new one on
                ``git``, ``states`` and ``homes``.
            logger (Optional[Logger]): Logger instance.
        """
        self.notes = notes
        self.git = git if git else TicketGit()
        self.trees = trees if trees else GitTrees(self.git)
        self.states = states if states else TicketStates(self.git)
        self.homes = homes if homes else TicketHomes(self.git)
        self.derived = derived if derived else DerivedFiles()
        self.scope = scope if scope else TaskScope(self.git, self.states)
        self.reach = AdoptionReach()
        self.additions = additions if additions else PlanAdditions(self.states)
        self.checker = PlanChecker()
        self.clean = CleanTrees()
        self.tracker = tracker if tracker else TicketTracker(self.git, self.states, self.homes)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refusals(self, task: str, foreign: Dict[str, str], verdict: ScopeVerdict) -> List[JsonTypes.Value]:
        """Return the entries of ``refused`` for one hand-off: another open ticket's files, then the plan's refusals.

        Args:
            task (str): The task ID of the hand-off.
            foreign (Dict[str, str]): Each file another open ticket owns, with that ticket.
            verdict (ScopeVerdict): The judgement of the hand-off against its task.

        Returns:
            List[JsonTypes.Value]: One entry per refused path, with its task, its owner and, for the plan's, its
            reason.

        Notes:
            A file sent to its owner is refused only with its whole hand-off: otherwise it is listed under ``sent``.
        """
        self.logger.debug("Refusals: task %s, %d foreign.", task, len(foreign))
        entries: List[JsonTypes.Value] = []
        for name, owner in sorted(foreign.items()):
            entries.append({"task": task, "file": name, "owner": owner})
        whole = {**verdict.refused, **verdict.sent} if verdict.refused else {}
        for name, owner in sorted(whole.items()):
            entries.append({"task": task, "file": name, "owner": owner, "reason": verdict.reasons[name]})
        return entries

    def _sent(self, task: str, verdict: ScopeVerdict, patch: Path) -> List[JsonTypes.Value]:
        """Return the files of an applied hand-off that go to their owner instead, each with what to change.

        Args:
            task (str): The task ID of the hand-off.
            verdict (ScopeVerdict): The judgement of the hand-off.
            patch (Path): Where the applied patch, with the owners' parts, is kept.

        Returns:
            List[JsonTypes.Value]: One entry per sent file: the task, the file, its owner and the problem to fix.
        """
        if verdict.sent:
            self.logger.warning(
                "Applied the hand-off of %s without %d files of other tasks, sent to their owners (TKT-19).",
                task,
                len(verdict.sent),
            )
        return [
            {
                "task": task,
                "file": name,
                "owner": owner,
                "problem": f"{task} changed this file of {owner} with its own work: its change was not applied. "  # noqa: E501
                f"Read it in {patch} and make it if {owner}'s work needs it.",
            }
            for name, owner in sorted(verdict.sent.items())
        ]

    def _block(
        self, top: Path, folder: Path, task: str, meta: JsonTypes.Object, verdict: ScopeVerdict
    ) -> JsonTypes.Object:
        """Set aside a hand-off with a path out of its task's scope, apply nothing of it, and say what blocks it.

        Args:
            top (Path): The ticket's home.
            folder (Path): The ticket's state folder.
            task (str): The task ID of the hand-off.
            meta (JsonTypes.Object): The record of the hand-off, with its ``worktree`` and ``branch``.
            verdict (ScopeVerdict): The judgement of the hand-off, with at least one refused path.

        Returns:
            JsonTypes.Object: The task and its ``blocked_by``: each refused path with the problem, as a worker
            reports it.

        Notes:
            The patch and its record move from ``pending/`` to ``refused/``, numbered like ``applied/``, so that
            the owner of a refused path can read the change, and the worker's worktree is removed (TKT-27): a retry
            starts a new one.
        """
        slug = self.states.slug(task)
        patch = folder / self.states.PENDING / f"{slug}.patch"
        meta_path = patch.with_suffix(".json")
        kept_folder = folder / self.states.REFUSED
        kept_folder.mkdir(parents=True, exist_ok=True)
        number = len(list(kept_folder.glob("*.patch"))) + 1
        kept = kept_folder / f"{number:03d}-{slug}.patch"
        patch.replace(kept)
        if meta_path.is_file():
            meta_path.replace(kept.with_suffix(".json"))
        self.remove_worktree(top, meta)
        blocked_by: List[JsonTypes.Value] = [
            {
                "file": name,
                "problem": f"Out of the scope of {task}: {verdict.reasons[name]}. "  # noqa: E501
                f"Nothing of its hand-off was applied, kept in {kept}.",
            }
            for name in sorted({**verdict.refused, **verdict.sent})
        ]
        self.logger.warning(
            "Applied nothing of the hand-off of %s: %d paths out of its scope (TKT-19).", task, len(blocked_by)
        )
        return {"task": task, "blocked_by": blocked_by}

    def _unrefreshed(self, state: JsonTypes.Object) -> Dict[str, List[str]]:
        """Return the tasks applied whose derived files are not written again yet, with the files each changed.

        Args:
            state (JsonTypes.Object): The ticket's state.

        Returns:
            Dict[str, List[str]]: Each task with its files, empty once an integration ended.
        """
        recorded = state.get(self.states.UNREFRESHED_KEY)
        found: Dict[str, List[str]] = {}
        for task, names in recorded.items() if isinstance(recorded, dict) else []:
            found[str(task)] = [str(name) for name in names] if isinstance(names, list) else []
        self.logger.debug("%d tasks applied have derived files to write again.", len(found))
        return found

    def _current_definitions(self, top: Path, ticket: str, state: JsonTypes.Object) -> List[str]:
        """Return the tasks whose recorded definition is still the plan's, before the harness adds paths to the plan.

        Args:
            top (Path): The ticket's home.
            ticket (str): The ticket ID.
            state (JsonTypes.Object): The ticket's state.

        Returns:
            List[str]: The task IDs.
        """
        changed = set(self.states.changed_ids(top, ticket, state))
        current = [task for task in self.states.definitions.recorded(state) if task not in changed]
        self.logger.debug("%d recorded definitions of %s are current.", len(current), ticket)
        return current

    def _record(self, top: Path, ticket: str, state: JsonTypes.Object) -> None:
        """Write the tree and the patch of the integrated work, then save the ticket's state.

        Args:
            top (Path): The ticket's home.
            ticket (str): The ticket ID.
            state (JsonTypes.Object): The ticket's state, whose ``base`` and ``tree`` are updated.
        """
        patch = self.states.state_dir(top, ticket) / self.states.INTEGRATED_PATCH
        state["base"] = self.git.head(top)
        state["tree"] = self.trees.snapshot(top)
        self.trees.write_patch(top, str(state["base"]), str(state["tree"]), patch)
        self.states.save_state(top, ticket, state)
        self.logger.debug("Recorded the integrated work of %s.", ticket)

    ############################
    # Publicly Exposed Methods #
    ############################

    def remove_worktree(self, main: Path, meta: JsonTypes.Object) -> None:
        """Remove a worker worktree and its harness branch once its hand-off is integrated or obsolete.

        Args:
            main (Path): The ticket's home.
            meta (JsonTypes.Object): The record of the hand-off, with its ``worktree`` and ``branch``.

        Notes:
            - The worker's temporary folder beside the main checkout goes with its worktree (TKT-27, L-206).
        """
        path = Path(str(meta.get("worktree") or ""))
        if str(path) and path.exists() and path.resolve() != main.resolve():
            code, _ = self.git.command(main, "worktree", "remove", "--force", str(path), check=False)
            if code != 0:
                self.logger.info("Could not remove the worktree %s.", path)
                self.notes.append(f"note: could not remove the worktree {path}.")
            elif self.clean.workers.worktree_of(path) == path:
                self.clean.remove_worker_temp(path)
        branch = str(meta.get("branch") or "")
        if branch.startswith(self.homes.WORKTREE_BRANCH_PREFIX) and self.git.branch_exists(main, branch):
            self.git.command(main, "branch", "-D", branch, check=False)
            self.logger.debug("Deleted the branch %s.", branch)

    def integrate(self, top: Path, ticket: str, tasks: List[str], resolved: bool) -> Tuple[JsonTypes.Object, int]:
        """Apply the hand-offs of the tasks to the ticket's home, in order, stopping at the first conflict.

        Args:
            top (Path): The checkout the command runs in.
            ticket (str): The ticket ID.
            tasks (List[str]): The task IDs, in task order.
            resolved (bool): Whether the conflict of the first task was resolved by hand.

        Returns:
            Tuple[JsonTypes.Object, int]: The tasks integrated, the conflicts, the files refused, the hand-offs
            refused as a whole with what blocks each, the paths added to their task, the files sent to their owners,
            the tasks left, the derived files written again and the tree of the integrated work; and 1 on a conflict,
            else 0.

        Raises:
            SETicketTreeError: When ``.rej`` files are left, or a task has no hand-off.
        """
        top = self.homes.require_home(top, ticket)
        left = self.trees.rejects(top)
        if left:
            self.logger.error("Refused integrate: %d .rej files are left.", len(left))
            raise SETicketTreeError(f"Resolve and delete these .rej files first: {', '.join(left)}.")
        folder = self.states.state_dir(top, ticket)
        state = self.states.load_state(top, ticket)
        owners = self.states.owners_of_files(top, ticket)
        done: List[JsonTypes.Value] = []
        conflicts: List[JsonTypes.Value] = []
        refused: List[JsonTypes.Value] = []
        blocked: List[JsonTypes.Value] = []
        added: List[JsonTypes.Value] = []
        sent: List[JsonTypes.Value] = []
        remaining = list(tasks)
        unrefreshed = self._unrefreshed(state)
        while remaining:
            task = remaining[0]
            patch = folder / self.states.PENDING / f"{self.states.slug(task)}.patch"
            meta_path = patch.with_suffix(".json")
            if not patch.is_file() and task in unrefreshed:
                self.logger.warning("%s was applied by an integration that was cut off: not applied again.", task)
                self.notes.append(f"note: {task} was already applied by an integration that was cut off.")
                done.append(task)
                remaining.pop(0)
                continue
            if not patch.is_file():
                self.logger.error("Refused integrate: %s has no hand-off.", task)
                raise SETicketTreeError(f"No hand-off for {task}: the worker must run handoff --task {task}.")
            meta: JsonTypes.Object = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
            listed = meta.get("files") or []
            statuses = [
                line.split("\t") for line in (listed if isinstance(listed, list) else []) if isinstance(line, str)
            ]
            changed = [line[1:] for line in statuses]
            listed_names = sorted({name for names in changed for name in names})
            derived = [name for name in listed_names if self.derived.is_derived(name)]
            names = [name for name in listed_names if name not in derived]
            foreign: Dict[str, str] = {}
            for name in names:
                owner = self.states.owner_of(name, owners)
                if owner:
                    foreign[name] = owner
            verdict = self.scope.judge(
                top, ticket, task, statuses, {*foreign, *derived}, str(meta.get("base_tree") or "HEAD")
            )
            if verdict.refused:
                refused.extend(self._refusals(task, foreign, verdict))
                blocked.append(self._block(top, folder, task, meta, verdict))
                remaining.pop(0)
                resolved = False
                continue
            excluded = [f"--exclude={name}" for name in [*foreign, *derived, *verdict.sent]]
            if not resolved and patch.stat().st_size:
                apply = ["apply", "--binary", "--whitespace=nowarn", *excluded]
                code, _ = self.git.command(top, *apply, "--check", str(patch), check=False)
                if code != 0:
                    self.git.command(top, *apply, "--reject", str(patch), check=False)
                    conflicts.append({"task": task, "rejects": list(self.trees.rejects(top)), "patch": str(patch)})
                    self.logger.info("The hand-off of %s conflicts.", task)
                    break
                self.git.command(top, *apply, str(patch))
            refused.extend(self._refusals(task, foreign, verdict))
            current = self._current_definitions(top, ticket, state)
            added.extend(dict(entry) for entry in self.additions.record(top, ticket, verdict.added))
            kept = [name for name in names if name not in foreign and name not in verdict.sent]
            applied = folder / self.states.APPLIED
            applied.mkdir(parents=True, exist_ok=True)
            number = len(list(applied.glob("*.patch"))) + 1
            kept_patch = applied / f"{number:03d}-{self.states.slug(task)}.patch"
            patch.replace(kept_patch)
            sent.extend(self._sent(task, verdict, kept_patch))
            if meta_path.is_file():
                meta_path.replace(applied / f"{number:03d}-{self.states.slug(task)}.json")
            integrated = state.get("integrated")
            state["integrated"] = [*(integrated if isinstance(integrated, list) else []), task]
            followed = [name for name in verdict.added.values() if name in current]
            self.states.definitions.record(self.states.plan_file(top, ticket, state), state, [*followed, task])
            paths = state.get(self.states.PATHS_KEY)
            if isinstance(paths, list):
                state[self.states.PATHS_KEY] = list(sorted({*(str(path) for path in paths), *kept}))
            unrefreshed[task] = sorted({*unrefreshed.get(task, []), *kept})
            state[self.states.UNREFRESHED_KEY] = {name: list(files) for name, files in unrefreshed.items()}
            self._record(top, ticket, state)
            self.remove_worktree(top, meta)
            done.append(task)
            remaining.pop(0)
            resolved = False
            self.logger.info("Integrated %s of %s.", task, ticket)
        written: List[str] = []
        if not conflicts:
            written, notes = self.derived.refresh(
                top, sorted({name for names in unrefreshed.values() for name in names})
            )
            self.notes.extend(f"note: {note}" for note in notes)
            state.pop(self.states.UNREFRESHED_KEY, None)
            self._record(top, ticket, state)
        result: JsonTypes.Object = {
            "integrated": done,
            "conflicts": conflicts,
            "refused": refused,
            "blocked_handoffs": blocked,
            "added": added,
            "sent": sent,
            "remaining": list(remaining),
            "derived": list(written),
            "tree": state.get("tree") or "",
        }
        return result, 1 if conflicts else 0

    def _give(
        self,
        top: Path,
        ticket: str,
        added: Dict[str, str],
        state: JsonTypes.Object,
        current: List[str],
    ) -> Tuple[List[Dict[str, str]], List[JsonTypes.Value]]:
        """Track the files given, write them in ``PLAN.md`` and keep the definitions of the integrated tasks current.

        Args:
            top (Path): The ticket's home.
            ticket (str): The ticket ID.
            added (Dict[str, str]): Each file given, with its task.
            state (JsonTypes.Object): The ticket's state.
            current (List[str]): The integrated tasks whose definition was current before.

        Returns:
            Tuple[List[Dict[str, str]], List[JsonTypes.Value]]: The files written to the plan, then those given to a
                fix task of a failing file, and those tracked.

        Notes:
            - **A file given to the fix task of a failing file no task owns is the ticket's own, not a task's of
              ``PLAN.md``** (TKT-19, T9.47): that fix task is no task of the plan, so nothing is written there and the
              approval stays; it is listed after the plan's files unless it was the ticket's own already, so that run
              again it is given nothing twice (TKT-23).
        """
        plan = {str(item.get("id")) for item in self.scope.plan_tasks(top, ticket)}
        before = {path: ticket for path in self.states.ticket_paths(self.states.load_state(top, ticket), ticket)}
        own = [name for name in sorted(added) if self.tracker.names_a_file(top, name)]
        tracked = self.tracker.track(top, ticket, own).get("added") if own else []
        adopted = self.additions.record(top, ticket, added, PlanAdditions.ADOPTED)
        fixed = [
            {"task": task, "file": name}
            for name, task in sorted(added.items())
            if task not in plan and not self.states.owner_of(name, before)
        ]
        if fixed:
            self.logger.info("Gave %d files of %s to a fix task of a failing file, as its own.", len(fixed), ticket)
        adopted = [*adopted, *fixed]
        followed = [entry["task"] for entry in adopted if entry["task"] in current]
        if followed:
            self.states.definitions.record(self.states.plan_file(top, ticket, state), state, followed)
            self.states.save_state(top, ticket, state)
        self.logger.debug("Gave %d files of %s.", len(adopted), ticket)
        return adopted, list(tracked) if isinstance(tracked, list) else []

    def adopt(
        self, top: Path, ticket: str, task: str, paths: List[str], present_only: bool = False
    ) -> JsonTypes.Object:
        """Give a task the files it needs that no task of the plan owns, in ``PLAN.md`` and 📝 Events (LV-P0-02).

        Args:
            top (Path): The ticket's home.
            ticket (str): The ticket ID.
            task (str): The task blocked by them.
            paths (List[str]): The files that block it, relative to the repository, absolute under the home or in a
                worker worktree.
            present_only (bool): Whether only the paths that name a file or a folder of the repository are given.

        Returns:
            JsonTypes.Object: ``adopted`` (each file given, with its ``task``), ``tracked`` (the files given that
                became the ticket's own files now), ``refused`` (each file another task or ticket holds, or a guard
                test no task owns, or a document of the ticket no task lists, or a path outside the repository, as
                given, with its ``owner``, ``reason``, ``guard``, true for a guard test, ``document``, true for a
                document of the ticket, ``behind``, true for a file ``origin/develop`` changed after the shared
                branch's base, ``tests_only``, true for a file that is no test asked for a test-writer, and ``held``,
                true for a file another open ticket holds, its ``owner``, which is then never a ``guard``), ``derived``
                (the derived files, which block nothing: the importers map is written again by ``integrate``, and the
                README graphs are drawn when the phase ends) and ``problems`` (what
                ``check_plan.py`` says of the plan now and did not say before: the push run's gate would stop on it) and
                ``absent`` (with ``present_only``, each path that names no file or folder of the home or of ``HEAD``,
                never given).

        Raises:
            SETicketTreeError: When a file given is to be recorded as the ticket's own and ``track`` refuses it: then
                nothing is given.

        Notes:
            - **A file given inside the ticket's areas brings its README** (TKT-19): when the adoption leaves a README
              with no owner, it is given to a doc-writer of the plan, or to the task, and listed under ``adopted``.
              The files inside the areas are listed under ``in_areas``.
            - A file the task already lists is in none of them: it was the task's already.
            - Run again, it gives nothing twice (TKT-23).
            - **Each path is read as the repository names it, before anything else** (TKT-19, T9.15): an absolute path
              under the home, or a path under a worker worktree ``.claude/worktrees/<name>/``, is given as the file
              relative to that tree (``RepositoryPath``), never as written; a path still outside the repository is
              refused, and neither derived nor ``absent``.
            - **A README is given alone** (TKT-29, L-144): its folder's graph is derived, drawn when the phase ends, so
              no task owns it and a graph file asked for is listed under ``derived``. A README used to be given with
              its graph files, or not at all (L-92).
            - **A guard test no task of the plan owns is never given** (TKT-19, T3.24): a convention test, or a test
              that walks the whole source tree, is refused with ``guard`` true, and the workflow stops the run.
            - **A file another open ticket holds is refused with ``held`` true, never as a guard** (TKT-16, L-221):
              what fails there comes from that ticket's uncommitted work, so the workflow drops the blocker and
              retries the task once, told so, instead of stopping the run for a plan change.
            - **A document of the ticket its task does not list is never given** (TKT-11, T7.07): ``PLAN.md``,
              ``TICKET.md`` and the documents the scribe and the explainer write are refused with ``document`` true,
              and the workflow stops the run for the plan change the person approves.
            - **A file ``origin/develop`` changed after the shared branch's base is never given, nor ``absent``**
              (TKT-16, T6.13): it is refused with ``behind`` true, even when the home lacks it, and the workflow stops
              the run for ``ticket_tree.py refresh``, which brings develop's version to the shared branch.
            - **A test-writer is never given a file that is no test** (TKT-4, T5.26): it is refused with ``tests_only``
              true, and the workflow stops the run for the plan change that gives it to a coding task.
            - **The fix task of a failing file no task owns is given a file no task owns, under the same checks**
              (TKT-19, T9.47): the Verify round's ``FIX-tests/x/test_a.py`` was refused every path as no task of the
              plan, and the run ended without a review. The file is recorded as the ticket's own, so that the checks'
              clean tree and ``finish`` take it, and ``PLAN.md`` is left as approved, as for the fix task's failing
              file; a test-writer's fix task is still refused a file that is no test.
            - **A path that names no file or folder of the repository is never a guard test** (TKT-19, T3.28): K14 of
              T3.28 named a path the Python pack's skeleton writes into a user's project, under ``tests/convention/``,
              and the run stopped on it as a guard. With ``present_only`` such a path is not given either: it is listed
              under ``absent``, and the workflow sends the failing test the task's problem names to its owner.
            - **Every file given that is in the home or in ``HEAD``, a deleted one included, is recorded as the
              ticket's own, as ``track`` does** (TKT-5, L-108): the clean tree of the checks and ``finish`` take only
              those, so an adopted file left out was neither checked nor committed (T5.28). A file not written yet is
              recorded by ``integrate``, once a hand-off brings it.
        """
        found = {name.strip(): self.scope.paths.relative(top, name) for name in paths if name.strip()}
        outside = sorted(given for given, name in found.items() if name is None)
        names = sorted({name for name in found.values() if name})
        derived = [name for name in names if self.derived.is_derived(name)]
        behind = set(self.scope.changed_on_develop(top, names)) if present_only else set()
        absent = [
            name
            for name in names
            if present_only and name not in derived and name not in behind and not self.tracker.names_a_file(top, name)
        ]
        for name in absent:
            self.logger.info("%s names no file or folder of the repository: not given to %s (TKT-19).", name, task)
        asked = [*(name for name in names if name not in derived and name not in absent), *outside]
        verdict = self.scope.adopt(top, ticket, task, asked)
        plan = top / self.states.ticket_folder(ticket) / "PLAN.md"
        before = self.checker.check_plan(plan, 1)
        state = self.states.load_state(top, ticket)
        current = self._current_definitions(top, ticket, state)
        adopted, tracked = self._give(top, ticket, verdict.added, state, current)
        problems = [problem for problem in self.checker.check_plan(plan, 1) if problem not in before]
        inside = self.reach.inside(top, ticket, verdict.added)
        readmes = self.reach.readmes(problems) if inside and len(inside) == len(verdict.added) else []
        if readmes:
            writer = self.reach.writer(self.scope.plan_tasks(top, ticket), task)
            more = self.scope.adopt(top, ticket, writer, readmes)
            given, owned = self._give(top, ticket, more.added, state, current)
            adopted, tracked = adopted + given, tracked + owned
            problems = [problem for problem in self.checker.check_plan(plan, 1) if problem not in before]
        for problem in problems:
            self.logger.warning("The plan of %s has a new problem after the adoption: %s", ticket, problem)
        refused: List[JsonTypes.Value] = [
            {
                "file": name,
                "owner": owner,
                "reason": verdict.reasons.get(name, ""),
                "guard": name not in verdict.held and bool(self.scope.guards.kind(top, name)),
                "document": bool(self.scope.document_of(ticket, name)),
                "behind": name in verdict.behind,
                "tests_only": name in verdict.tests_only,
                "held": name in verdict.held,
            }
            for name, owner in sorted(verdict.refused.items())
        ]
        self.logger.info("Gave %d files to %s of %s, %d refused.", len(adopted), task, ticket, len(refused))
        return {
            "adopted": [dict(entry) for entry in adopted],
            "tracked": list(tracked),
            "in_areas": list(inside),
            "refused": refused,
            "derived": list(derived),
            "problems": list(problems),
            "absent": list(absent),
        }
