from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.module.spec.mockup.mockup import Mockup
from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.model.module.spec.screenshot.screenshot import Screenshot
from hscaffold.module.spec.freshness.exception import SESpecFreshnessOptionsInvalid
from hscaffold.module.spec.gate.base.base import SpecGateBase
from hscaffold.module.spec.mockup.source.source import MockupSources


class FreshnessScope:
    """Narrow the freshness check to one screen, or to the screens a change touches.

    Attributes:
        root (Path): The project root, where Git runs.
        screen (Optional[str]): The screen ID of ``--screen``.
        changed (bool): Whether ``--changed`` is given.
        base (Optional[str]): The reference of ``--base``.
        git (GitProcess): The only way Git is called.
        logger (Logger): Logger instance.

    Notes:
        - Only the pages to check are narrowed: the fingerprints are still resolved against the whole tree.
        - Git is used only for ``--changed``.
    """

    def __init__(
        self,
        root: Path,
        screen: Optional[str] = None,
        changed: bool = False,
        base: Optional[str] = None,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the scope of one check.

        Args:
            root (Path): The project root.
            screen (Optional[str]): The screen ID to check, every screen when ``None``.
            changed (bool): Whether to check only what changed since the base.
            base (Optional[str]): The reference the changes are counted from.
            git (Optional[GitProcess]): The Git process, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = root
        self.screen = screen
        self.changed = changed
        self.base = base
        self.git = git if git else GitProcess()

    ############################
    # Internal Helpers Methods #
    ############################

    def _screen_pages(self, screen: str, states: Sequence[ScreenState], problem_pages: Set[str]) -> Set[str]:
        """Find the pages of one screen.

        Args:
            screen (str): The screen ID, in any case.
            states (Sequence[ScreenState]): The screen states of the tree.
            problem_pages (Set[str]): The pages that have a problem.

        Returns:
            Set[str]: The screen pages.

        Raises:
            SESpecFreshnessOptionsInvalid: When no page is of this screen.
        """
        wanted = screen.lower()
        pages = {state.page for state in states if state.screen.lower() == wanted}
        pages.update(page for page in problem_pages if Path(page).name.startswith(f"{wanted}-"))
        if not pages:
            self.logger.error("No screen page is of the screen %s.", screen)
            raise SESpecFreshnessOptionsInvalid(
                f"Unknown screen: {screen!r}.", "Give the ID of a screen that has a page, such as S-F6-01."
            )
        self.logger.debug("The screen %s has %d pages.", screen, len(pages))
        return pages

    def _changed_pages(
        self,
        states: Sequence[ScreenState],
        items: Sequence[Tuple[Mockup, ScreenState]],
        shots: Sequence[Screenshot],
        interfaces: Sequence[InterfaceConfig],
        problem_pages: Set[str],
        changed: Set[str],
    ) -> Set[str]:
        """Find the pages a change touches.

        Args:
            states (Sequence[ScreenState]): The screen states of the tree.
            items (Sequence[Tuple[Mockup, ScreenState]]): The mock-ups, each with its state.
            shots (Sequence[Screenshot]): The screenshots.
            interfaces (Sequence[InterfaceConfig]): The declared interfaces, which name the design tokens.
            problem_pages (Set[str]): The pages that have a problem.
            changed (Set[str]): The changed files, relative to the root.

        Returns:
            Set[str]: The screen pages.
        """
        sources = MockupSources(self.root)
        tokens = {interface.name: interface.design_tokens for interface in interfaces}
        screens = {shot.screen for shot in shots if shot.path in changed}
        pages = problem_pages & changed
        pages.update(state.page for state in states if state.page in changed or state.screen in screens)
        for mockup, state in items:
            paths = sources.paths(state, mockup.persona, tokens.get(mockup.interface))
            files = {path.relative_to(self.root).as_posix() for path in paths}
            files.add(mockup.path)
            if files & changed:
                pages.add(state.page)
        self.logger.debug("%d changed files touch %d pages.", len(changed), len(pages))
        return pages

    ############################
    # Publicly Exposed Methods #
    ############################

    def validate(self) -> None:
        """Refuse a wrong use of the options.

        Raises:
            SESpecFreshnessOptionsInvalid: When ``--changed`` has no base, or a base is given without ``--changed``.
        """
        if self.changed and not (self.base and self.base.strip()):
            self.logger.error("--changed is given without a base.")
            raise SESpecFreshnessOptionsInvalid("--changed needs a base.", "Give it with --base <ref>.")
        if not self.changed and self.base is not None:
            self.logger.error("--base is given without --changed.")
            raise SESpecFreshnessOptionsInvalid("--base is only used with --changed.", "Add --changed or drop --base.")
        self.logger.debug("The options of the check are accepted.")

    def is_partial(self) -> bool:
        """Tell whether only a part of the tree is checked.

        Returns:
            bool: True when a screen or a change narrows the check.
        """
        return self.screen is not None or self.changed

    def pages(
        self,
        states: Sequence[ScreenState],
        items: Sequence[Tuple[Mockup, ScreenState]],
        shots: Sequence[Screenshot],
        interfaces: Sequence[InterfaceConfig],
        problems: Sequence[str],
        changed: Optional[Sequence[str]],
    ) -> Optional[Set[str]]:
        """Select the screen pages to check.

        Args:
            states (Sequence[ScreenState]): The screen states of the tree.
            items (Sequence[Tuple[Mockup, ScreenState]]): The mock-ups, each with its state.
            shots (Sequence[Screenshot]): The screenshots.
            interfaces (Sequence[InterfaceConfig]): The declared interfaces.
            problems (Sequence[str]): The problems of the pages, each ``<page>:<line>: <reason>``.
            changed (Optional[Sequence[str]]): The changed files, ``None`` without the change filter.

        Returns:
            Optional[Set[str]]: The screen pages, ``None`` when the whole tree is checked.

        Raises:
            SESpecFreshnessOptionsInvalid: When the screen given has no page.
        """
        if not self.is_partial():
            self.logger.debug("The whole tree is checked.")
            return None
        problem_pages = {problem.split(":", 1)[0] for problem in problems}
        selected: Optional[Set[str]] = None
        if self.screen is not None:
            selected = self._screen_pages(self.screen, states, problem_pages)
        if changed is not None:
            touched = self._changed_pages(states, items, shots, interfaces, problem_pages, set(changed))
            selected = touched if selected is None else selected & touched
        self.logger.info("The check is narrowed to %s pages.", "all" if selected is None else len(selected))
        return selected

    async def changed_files(self) -> Optional[List[str]]:
        """List the files changed since the base.

        Returns:
            Optional[List[str]]: The changed files relative to the root, ``None`` without ``--changed``.

        Raises:
            SESpecBaseUnreadable: When the base cannot be read.
        """
        if not self.changed:
            self.logger.debug("No changed file is listed without --changed.")
            return None
        base = SpecGateBase(self.root, self.git)
        commit = await base.resolve(self.base or "")
        files = await base.changed(commit)
        self.logger.info("%d files changed since the base %s.", len(files), self.base)
        return files
