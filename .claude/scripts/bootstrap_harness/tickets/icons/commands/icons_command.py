from __future__ import annotations

# Standard library imports
import argparse
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.plans.models.exceptions import SEPlanError
from bootstrap_harness.plans.rendering.plan_page import PlanPage
from bootstrap_harness.tickets.icons.icon_check import IconCheck
from bootstrap_harness.tickets.icons.icon_list import IconList
from bootstrap_harness.tickets.icons.models.exceptions import SEIconError
from bootstrap_harness.tickets.icons.page_restyler import PageRestyler
from bootstrap_harness.tickets.icons.repository_pages import RepositoryPages
from bootstrap_harness.tickets.tree.state.done_definition import DoneDefinition


class IconsCommand(HarnessCommand):
    """The command ``icons.py restyle|check|same``: the icons of the specification and ticket pages (REQ-T07-09).

    Attributes:
        ACTIONS (Tuple[str, ...]): The actions of the command.
        ONLY (Tuple[str, ...]): The values of ``--only``.
        SPEC (str): The kind of a specification page.
        TICKET (str): The kind of a ticket document.
        PLAN (str): The file name of a plan, whose readable view is rendered before it is compared.
        logger (Logger): Logger instance.

    Notes:
        - ``icons.py restyle [--only specs|tickets] [--root DIR] [--done ID,ID...]`` writes every restyled page and
          prints ``restyled <n> page(s)``.
        - ``icons.py check`` prints ``<path>: <problem>`` for each problem and exits 1 when there is any.
        - ``icons.py same --ref REF`` prints each page whose text changed beyond icons and anchors since ``REF``,
          and exits 1 when there is any. A page absent at ``REF`` is skipped. A ``PLAN.md`` at ``REF`` is first
          rendered like the current readable view, so a re-render of its view is no change.
        - **Only the ticket folders of ``--done``**, else those of ``DoneDefinition.done_tickets``, are touched:
          an open ticket is read, for its links, and never written.
        - Running it again on the same input changes nothing (TKT-23).
    """

    ACTIONS: ClassVar[Tuple[str, ...]] = ("restyle", "check", "same")
    ONLY: ClassVar[Tuple[str, ...]] = ("specs", "tickets")
    SPEC: ClassVar[str] = "spec"
    TICKET: ClassVar[str] = "ticket"
    PLAN: ClassVar[str] = "PLAN.md"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))

    ############################
    # Internal Helpers Methods #
    ############################

    def _parser(self) -> argparse.ArgumentParser:
        """Build the argument parser.

        Returns:
            argparse.ArgumentParser: The parser.
        """
        parser = argparse.ArgumentParser(prog="icons.py", description="Restyle, check and compare the icons of pages.")
        parser.add_argument("action", choices=self.ACTIONS)
        parser.add_argument("--only", choices=self.ONLY, default=None)
        parser.add_argument("--root", default=None)
        parser.add_argument("--done", default=None)
        parser.add_argument("--ref", default=None)
        return parser

    def _default_root(self) -> Path:
        """Return the root of the repository that holds this file.

        Returns:
            Path: The root.
        """
        return Path(__file__).resolve().parents[6]

    def _pages(
        self, pages: RepositoryPages, only: Optional[str], done: Optional[str], root: Path
    ) -> List[Tuple[Path, str]]:
        """List the pages to work on, with their kind.

        Args:
            pages (RepositoryPages): The pages of the repository.
            only (Optional[str]): ``specs`` or ``tickets`` to keep one family, else both.
            done (Optional[str]): The comma-separated IDs of the done tickets, else asked of ``DoneDefinition``.
            root (Path): The root of the repository.

        Returns:
            List[Tuple[Path, str]]: Each page and its kind.
        """
        chosen: List[Tuple[Path, str]] = []
        if only in (None, "specs"):
            chosen.extend((page, self.SPEC) for page in pages.spec_pages())
        if only in (None, "tickets"):
            if done is not None:
                tickets = sorted(item.strip() for item in done.split(",") if item.strip())
            else:
                tickets = sorted(DoneDefinition().done_tickets(root))
            chosen.extend((page, self.TICKET) for page in pages.ticket_pages(tickets))
        self.logger.debug("Working on %d pages.", len(chosen))
        return chosen

    def _linked(self, pages: RepositoryPages) -> Dict[Path, Set[str]]:
        """Gather the anchors asked of every page, from every specification page and ticket document.

        Args:
            pages (RepositoryPages): The pages of the repository.

        Returns:
            Dict[Path, Set[str]]: The anchors asked of each page.
        """
        every = pages.spec_pages() + pages.ticket_pages(pages.ticket_folders())
        return pages.linked_anchors(every)

    def _restyle(self, chosen: List[Tuple[Path, str]], icons: IconList, linked: Dict[Path, Set[str]]) -> int:
        """Write every page whose restyle differs.

        Args:
            chosen (List[Tuple[Path, str]]): The pages and their kind.
            icons (IconList): The list of icons.
            linked (Dict[Path, Set[str]]): The anchors asked of each page.

        Returns:
            int: The exit code.
        """
        restyler = PageRestyler(icons)
        written = 0
        for page, kind in chosen:
            before = page.read_text(encoding="utf-8")
            after = restyler.restyle(before, kind, linked.get(page, set()))
            if after != before:
                page.write_text(after, encoding="utf-8")
                written += 1
                self.logger.info("Restyled %s.", page)
        print(f"restyled {written} page(s)")
        return 0

    def _check(self, chosen: List[Tuple[Path, str]], icons: IconList, root: Path) -> int:
        """Print the problems of every page.

        Args:
            chosen (List[Tuple[Path, str]]): The pages and their kind.
            icons (IconList): The list of icons.
            root (Path): The root of the repository.

        Returns:
            int: 1 when there is a problem, else 0.
        """
        check = IconCheck(icons)
        found = 0
        for page, kind in chosen:
            for problem in check.problems(page.read_text(encoding="utf-8"), kind):
                print(f"{page.relative_to(root).as_posix()}: {problem}")
                found += 1
        return 1 if found else 0

    def _before(self, name: str, text: str) -> str:
        """Return the text of a page at a ref, in the form the current renderer writes.

        Args:
            name (str): The path of the page, relative to the root.
            text (str): The text of the page at the ref.

        Returns:
            str: A ``PLAN.md`` rendered like the current readable view, so that a re-render is not a change of
                words, else the text unchanged. A plan that cannot be rendered is kept as it is.
        """
        if Path(name).name != self.PLAN:
            return text
        try:
            return PlanPage().render(text)
        except SEPlanError as error:
            self.logger.debug("The plan %s at the ref cannot be rendered (%s).", name, type(error).__name__)
            return text

    def _same(self, chosen: List[Tuple[Path, str]], icons: IconList, root: Path, ref: str) -> int:
        """Print each page whose plain text differs from its text at a ref.

        Args:
            chosen (List[Tuple[Path, str]]): The pages and their kind.
            icons (IconList): The list of icons.
            root (Path): The root of the repository.
            ref (str): The git ref to compare with.

        Returns:
            int: 1 when a page differs, else 0.
        """
        check = IconCheck(icons)
        found = 0
        for page, _ in chosen:
            name = page.relative_to(root).as_posix()
            shown = subprocess.run(
                ["git", "-C", str(root), "show", f"{ref}:{name}"], capture_output=True, text=True, check=False
            )
            if shown.returncode != 0:
                self.logger.debug("%s is absent at %s.", name, ref)
                continue
            if not check.same_text(self._before(name, shown.stdout), page.read_text(encoding="utf-8")):
                print(f"{name}: its text changed beyond icons and anchors")
                found += 1
        return 1 if found else 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Run the action asked.

        Args:
            argv (List[str]): The arguments of the command line, without the program name.

        Returns:
            int: The exit code of the command.
        """
        args = self._parser().parse_args(argv)
        root = Path(args.root) if args.root else self._default_root()
        try:
            icons = IconList(root)
            icons.entries()
            pages = RepositoryPages(root)
            chosen = self._pages(pages, args.only, args.done, root)
            if args.action == "restyle":
                return self._restyle(chosen, icons, self._linked(pages))
            if args.action == "check":
                return self._check(chosen, icons, root)
            if not args.ref:
                print("same needs --ref")
                return 2
            return self._same(chosen, icons, root, args.ref)
        except SEIconError as error:
            print(f"icons.py: {error}")
            return 1
