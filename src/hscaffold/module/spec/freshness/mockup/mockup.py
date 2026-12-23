from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.module.spec.freshness.enums import FreshnessCheck, FreshnessProblem, FreshnessStatus
from hscaffold.model.module.spec.freshness.finding.finding import FreshnessFinding
from hscaffold.model.module.spec.mockup.mockup import Mockup
from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.module.spec.mockup.file.file import MockupFile
from hscaffold.module.spec.mockup.source.source import MockupSources


class MockupFreshness:
    """The judge of the freshness of the mock-ups the declared states call for.

    Attributes:
        HINT (ClassVar[str]): The command that draws the mock-ups of a screen.
        root (Path): The project root the mock-ups and their sources are relative to.
        logger (Logger): The logger of the class.
    """

    HINT: ClassVar[str] = "hscaffold spec gui mockups --screen {screen}"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the judge of the mock-ups of one project.

        Args:
            root (Path): The project root.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = root

    ############################
    # Internal Helpers Methods #
    ############################

    def _sources(self, mockup: Mockup, state: ScreenState, interfaces: Sequence[InterfaceConfig]) -> List[str]:
        """List the sources of one mock-up, as they are named in a finding.

        Args:
            mockup (Mockup): The mock-up.
            state (ScreenState): Its screen state.
            interfaces (Sequence[InterfaceConfig]): The interfaces, which give the design tokens.

        Returns:
            List[str]: The posix paths relative to the root, sorted.
        """
        tokens = next((item.design_tokens for item in interfaces if item.name == mockup.interface), None)
        self.logger.debug("The mock-up %s takes the design tokens %s.", mockup.path, tokens)
        paths = MockupSources(self.root).paths(state, mockup.persona, tokens)
        return [path.relative_to(self.root).as_posix() for path in paths]

    def _finding(self, mockup: Mockup, problem: FreshnessProblem, message: str) -> FreshnessFinding:
        """Build the failure of one mock-up.

        Args:
            mockup (Mockup): The mock-up.
            problem (FreshnessProblem): What is wrong with it.
            message (str): The sentence that says it.

        Returns:
            FreshnessFinding: The finding, with the command that redraws the screen.
        """
        self.logger.debug("The mock-up %s is %s.", mockup.path, problem.value)
        return FreshnessFinding(
            status=FreshnessStatus.FAIL,
            check=FreshnessCheck.MOCKUP,
            problem=problem,
            screen=mockup.screen,
            state=mockup.state,
            persona=mockup.persona,
            device=mockup.device,
            path=mockup.path,
            message=message,
            hint=self.HINT.format(screen=mockup.screen),
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def judge(
        self, items: Sequence[Tuple[Mockup, ScreenState]], interfaces: Sequence[InterfaceConfig]
    ) -> List[FreshnessFinding]:
        """Judge whether each mock-up exists and is fresh.

        Args:
            items (Sequence[Tuple[Mockup, ScreenState]]): Each mock-up the declared states call for, with its state.
            interfaces (Sequence[InterfaceConfig]): The interfaces, which give the design tokens.

        Returns:
            List[FreshnessFinding]: One failure for each missing or stale mock-up, in the order of the items.

        Notes:
            - A skeleton mock-up counts as present.
            - **It only reads**: it never writes a file and never starts a browser.
        """
        findings: List[FreshnessFinding] = []
        for mockup, state in items:
            path = self.root / mockup.path
            if not path.is_file():
                message = f"The mock-up {mockup.path} is missing."
                findings.append(self._finding(mockup, FreshnessProblem.MISSING, message))
            elif MockupFile().sources(path) != mockup.sources:
                sources = ", ".join(self._sources(mockup, state, interfaces))
                message = f"The mock-up {mockup.path} is stale: one of its sources changed ({sources})."
                findings.append(self._finding(mockup, FreshnessProblem.STALE, message))
            else:
                self.logger.debug("The mock-up %s is fresh.", mockup.path)
        self.logger.info("Judged %d mock-ups, %d of them missing or stale.", len(items), len(findings))
        return findings
