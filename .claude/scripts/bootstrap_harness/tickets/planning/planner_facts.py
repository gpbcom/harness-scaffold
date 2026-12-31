from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.checks.check_tools import CheckTools
from bootstrap_harness.layout.derived_files import DerivedFiles
from bootstrap_harness.reports.gantt.areas.area_resolver import AreaResolver
from bootstrap_harness.tickets.planning.area_importers import AreaImporters
from bootstrap_harness.tickets.planning.prerequisite_interfaces import PrerequisiteInterfaces
from bootstrap_harness.tickets.start.start_rule import StartRule
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError


class PlannerFacts:
    """The facts every plan needs, gathered before the planner runs, so that it reads them instead of searching.

    Attributes:
        ROOT_SHARED_FILES (Tuple[str, ...]): The workspace's lock files and root manifests.
        SHARED_PREFIXES (Tuple[str, ...]): The folders whose pages no area lock covers.
        NEAR_LIMIT_MARGIN (int): How far below the folder limit a folder counts as near it.
        tickets (StartRule): The start rule of ``tickets.py``, which reads the open tickets, their files and the
            ticket graph.
        checks (CheckTools): The parts of the verifier's checks, which count the Python files of each folder.
        git (TicketGit): Runs git.
        interfaces (PrerequisiteInterfaces): Writes the interfaces of the prerequisites.
        importers (AreaImporters): Writes the importers of the names of the areas.
        derived (DerivedFiles): Finds the container folders, whose READMEs several tickets tend to change.
        logger (Logger): Logger instance.

    Notes:
        - The page holds the open tickets and the files each holds (their plan and their recorded files), and the
          tickets committed on ``feature/tickets`` but not merged: a plan that changes one of them waits for that
          ticket (file lock, TKT-16). Then the shared files, each with the ticket that holds it now; the folders that
          already hold, on ``HEAD`` plus every open ticket's files, four or more of the five Python files ``AGENT.md``
          allows; the public interface of each prerequisite of the ticket graph (LV-P0-06, TKT-3); and the files that
          import each public name of the ticket's areas, which need an owner when the plan changes that name.
        - **The facts are read deterministically, from git and the files: no model judges them.** Each section says
          when it is truncated, so that a cap is never silent.
    """

    ROOT_SHARED_FILES: ClassVar[Tuple[str, ...]] = (
        "uv.lock",
        "pyproject.toml",
        "pnpm-lock.yaml",
        "package.json",
        "pnpm-workspace.yaml",
    )
    SHARED_PREFIXES: ClassVar[Tuple[str, ...]] = ("docs/technical/",)
    NEAR_LIMIT_MARGIN: ClassVar[int] = 1

    def __init__(
        self,
        tickets: StartRule,
        checks: CheckTools,
        git: Optional[TicketGit] = None,
        interfaces: Optional[PrerequisiteInterfaces] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the facts.

        Args:
            tickets (StartRule): The start rule of ``tickets.py``.
            checks (CheckTools): The parts of the verifier's checks.
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            interfaces (Optional[PrerequisiteInterfaces]): Writes the interfaces section. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.tickets = tickets
        self.checks = checks
        self.git = git if git else TicketGit()
        self.interfaces = interfaces if interfaces else PrerequisiteInterfaces(tickets, self.git)
        self.derived = DerivedFiles()
        self.importers = AreaImporters()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _finished(self, main: Path) -> Set[str]:
        """Return the tickets committed on the shared branch and not merged yet.

        Args:
            main (Path): The main checkout.

        Returns:
            Set[str]: The ticket IDs, none when git cannot tell.
        """
        try:
            finished: Set[str] = self.tickets.ledger.finished_tickets(main, self.tickets.ledger.develop_ref(main))
        except SETicketTreeError:
            self.logger.debug("The finished tickets are not known.")
            finished = set()
        return finished

    def _held_by(self, main: Path, ticket: str) -> Dict[str, Set[str]]:
        """Return every other open or finished ticket with the files it holds (TKT-16).

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket planned.

        Returns:
            Dict[str, Set[str]]: Each other ticket and its files.
        """
        self.logger.debug("Held by: main %s, ticket %s.", main, ticket)
        found: Dict[str, Set[str]] = {}
        for other in self.tickets.ledger.open_tickets(main):
            if other != ticket:
                found[other] = self.tickets.plans.held_files(main, other)
        for other in sorted(self._finished(main)):
            if other != ticket and other not in found:
                found[other] = self.tickets.plans.plan_files(main, other)
        return found

    def _open_section(self, holders: Dict[str, Set[str]], finished: Set[str]) -> List[str]:
        """Write the open tickets and their files.

        Args:
            holders (Dict[str, Set[str]]): Each other ticket and its files.
            finished (Set[str]): The tickets committed on the shared branch and not merged.

        Returns:
            List[str]: The lines of the section.
        """
        self.logger.debug("Open section: %d holders, %d finished.", len(holders), len(finished))
        lines = ["## 🔒 Open tickets and the files they hold (file lock, TKT-16)", ""]
        if not holders:
            return [*lines, "- None: no other ticket is open or waiting to be merged.", ""]
        lines += [
            "A task of this plan that changes one of these files, or a file under one of these folders, makes the "
            "ticket wait for its holder: plan around them.",
            "",
        ]
        for other, files in sorted(holders.items(), key=lambda item: self.tickets.ledger.key(item[0])):
            state = "committed on feature/tickets, not merged" if other in finished else "open"
            listed = ", ".join(f"`{name}`" for name in sorted(files)) or "no file known yet"
            lines.append(f"- **{other}** ({state}): {listed}")
        return [*lines, ""]

    def _shared_candidates(self, main: Path, holders: Dict[str, Set[str]]) -> List[str]:
        """Return the shared files: the root files, the container READMEs, the design pages, held files no area covers.

        Args:
            main (Path): The main checkout.
            holders (Dict[str, Set[str]]): Each other ticket and its files.

        Returns:
            List[str]: The files, sorted.
        """
        self.logger.debug("Shared candidates: main %s, %d holders.", main, len(holders))
        readmes = [f"{folder}/README.md" for folder in self.derived.container_folders(main)]
        names: Set[str] = {name for name in (*self.ROOT_SHARED_FILES, *readmes) if (main / name).is_file()}
        for files in holders.values():
            names |= {name for name in files if any(name.startswith(prefix) for prefix in self.SHARED_PREFIXES)}
            names |= {name for name in files if "/" not in name.strip("/") or not AreaResolver.AREA.search(name)}
        return sorted(names)

    def _shared_section(self, main: Path, holders: Dict[str, Set[str]]) -> List[str]:
        """Write the shared files, each with the ticket that holds it.

        Args:
            main (Path): The main checkout.
            holders (Dict[str, Set[str]]): Each other ticket and its files.

        Returns:
            List[str]: The lines of the section.
        """
        self.logger.debug("Shared section: main %s, %d holders.", main, len(holders))
        lines = [
            "## 🧩 Shared files",
            "",
            "Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when "
            "the ticket must change it.",
            "",
            "| File | Held by |",
            "| --- | --- |",
        ]
        for name in self._shared_candidates(main, holders):
            owners = sorted(
                other for other, files in holders.items() if any(self.tickets.covers(f, name) for f in files)
            )
            lines.append(f"| `{name}` | {', '.join(owners) if owners else 'free'} |")
        listed = self.git.command(main, "ls-files", *self.SHARED_PREFIXES, check=False)[1]
        pages = [name for name in listed.splitlines() if name]
        held = {row.split("`")[1] for row in lines if row.startswith("| `")}
        free = [name for name in pages if name not in held]
        if free:
            folders = ", ".join(f"`{prefix}`" for prefix in self.SHARED_PREFIXES)
            lines += ["", f"The other {len(free)} page(s) of {folders} are free."]
        return [*lines, ""]

    def _in_areas(self, folder: str, areas: Set[str]) -> bool:
        """Tell whether a folder lies in one of the ticket's areas.

        Args:
            folder (str): The folder.
            areas (Set[str]): The ticket's areas, ``*`` for every folder.

        Returns:
            bool: ``True`` when an area covers it.
        """
        return "*" in areas or any(self.tickets.covers(area, folder) for area in areas)

    def _folder_section(self, main: Path, areas: Set[str]) -> List[str]:
        """Write the folders of the ticket's areas at or near the folder limit, on ``HEAD`` and the open tickets' files.

        Args:
            main (Path): The main checkout.
            areas (Set[str]): The ticket's areas.

        Returns:
            List[str]: The lines of the section.
        """
        lines = ["## 📁 Folders at or near the folder limit (AGENT.md, File shape)", ""]
        try:
            rules_root = main if (main / self.checks.counts.CONVENTION_RULES).is_file() else self.checks.repository.ROOT
            rules = self.checks.counts.load_convention_rules(rules_root)
        except (FileNotFoundError, ImportError) as error:
            self.logger.info("The convention rules could not be read (%s).", type(error).__name__)
            return [*lines, f"- Not known: the convention rules could not be read ({type(error).__name__}).", ""]
        files = set(self.git.command(main, "ls-tree", "-r", "--name-only", "HEAD", check=False)[1].splitlines())
        owners: Dict[str, List[str]] = {}
        for ticket, paths in self.checks.repository.open_ticket_files(main).items():
            for path in paths:
                owners.setdefault(path, []).append(ticket)
                if (main / path).is_file():
                    files.add(path)
                else:
                    files.discard(path)
        limit = int(rules.FOLDER_LIMIT)
        near = [
            (folder, paths)
            for folder, paths in sorted(self.checks.counts.python_file_counts(sorted(files), rules_root).items())
            if len(paths) >= limit - self.NEAR_LIMIT_MARGIN and self._in_areas(folder, areas)
        ]
        scope = "every folder" if "*" in areas else f"the folders of the ticket's areas ({', '.join(sorted(areas))})"
        lines += [
            f"The limit is {limit} Python files a folder, `__init__.py` and `conftest.py` left out, "
            f"counted in {scope}. A task that adds a file to a folder at the limit plans a sub-folder and moves the "
            "files by entity type.",
            "",
        ]
        if not near:
            return [
                *lines,
                f"- None: every such folder holds fewer than {limit - self.NEAR_LIMIT_MARGIN} Python files.",
                "",
            ]
        lines += ["| Folder | Python files | Open tickets adding files |", "| --- | --- | --- |"]
        for folder, paths in near:
            adding = sorted({ticket for path in paths for ticket in owners.get(path, [])})
            lines.append(f"| `{folder}` | {len(paths)} of {limit} | {', '.join(adding) or 'none'} |")
        return [*lines, ""]

    ############################
    # Publicly Exposed Methods #
    ############################

    def facts(self, main: Path, ticket: str) -> Tuple[str, Dict[str, int]]:
        """Return the facts page of a ticket and the counts of its summary.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket planned.

        Returns:
            Tuple[str, Dict[str, int]]: The page, and the count of open tickets, shared files, folders near the limit
            and interface lines.
        """
        holders = self._held_by(main, ticket)
        finished = self._finished(main)
        graph = self.tickets.graph_file
        areas = graph.area_of(graph.graph(main), ticket)
        folders = self._folder_section(main, areas)
        importers = self.importers.importers_section(main, areas)
        interfaces = self.interfaces.interfaces_section(main, ticket)
        shared = self._shared_section(main, holders)
        head = self.git.command(main, "rev-parse", "--short", "HEAD", check=False)[1]
        page = [
            f"# 🧭 Planner facts: {ticket}",
            "",
            f"Written by `.claude/scripts/tickets/planning/planner_facts.py` on `{head}` before the planner ran "
            "(LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.",
            "",
            *self._open_section(holders, finished),
            *shared,
            *folders,
            *interfaces,
            *importers,
        ]
        counts = {
            "open tickets": len(holders),
            "shared files": sum(1 for line in shared if line.startswith("| `")),
            "folders near the limit": sum(1 for line in folders if line.startswith("| `")),
            "interface lines": sum(1 for line in interfaces if line.startswith(("- `", "  - `"))),
        }
        self.logger.info("Gathered the planner facts of %s.", ticket)
        return "\n".join(page).rstrip() + "\n", counts
