from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.extension.pack.catalog import PackRuleCatalog
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand
from hscaffold.model.module.ticket.done.pack.pack import DonePack
from hscaffold.model.module.ticket.done.step.step import DoneStep


class ConventionSelection:
    """Select the convention checks the push run still runs for each language pack (UC-F7-03).

    Attributes:
        SUITE_FOLDER (ClassVar[str]): The folder of a pack's convention suite, below the folder of the pack.
        STEP_NAME (ClassVar[str]): The name of the command that runs the convention suite.
        TEST (ClassVar[str]): The name of the toolchain command that runs the tests.
        INSTALL (ClassVar[str]): The name of the toolchain command that installs the dependencies.
        logger (Logger): Logger instance.

    Notes:
        - The convention command is the test command followed by ``SUITE_FOLDER``, so no language is named here.
        - A pack without a suite gets no step: its rules name commands the push run does not run again (REQ-T06-32).
        - ``select`` runs nothing.
    """

    SUITE_FOLDER: ClassVar[str] = PackRuleCatalog.TARGET_ROOT
    STEP_NAME: ClassVar[str] = "convention"
    TEST: ClassVar[str] = "test"
    INSTALL: ClassVar[str] = "install"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the selection.

        Args:
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when it is ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _steps(self, item: DonePack, tree: Path) -> List[DoneStep]:
        """Choose the convention steps of one pack.

        Args:
            item (DonePack): The steps chosen for the pack on the merged tree.
            tree (Path): The root of the tree.

        Returns:
            List[DoneStep]: The install steps then the convention step, or nothing when the pack has no test step or
                no convention suite.
        """
        test = next((step for step in item.steps if step.command.name == type(self).TEST), None)
        if test is None:
            self.logger.debug("Pack %s has no test step, so it runs no convention check.", item.pack)
            return []
        if not (tree / test.folder / type(self).SUITE_FOLDER).is_dir():
            self.logger.debug("Pack %s has no convention suite in %s.", item.pack, test.folder)
            return []
        command = ToolchainCommand(
            name=type(self).STEP_NAME,
            arguments=[*test.command.arguments, type(self).SUITE_FOLDER],
            working_folder=test.command.working_folder,
            cost_class=test.command.cost_class,
        )
        installs = [step for step in item.steps if step.command.name == type(self).INSTALL]
        self.logger.debug("Pack %s runs its convention suite in %s.", item.pack, test.folder)
        return [*installs, DoneStep(pack=item.pack, folder=test.folder, command=command)]

    ############################
    # Publicly Exposed Methods #
    ############################

    def select(self, selected: Sequence[DonePack], tree: Path) -> List[DonePack]:
        """Select the convention steps of each language pack.

        Args:
            selected (Sequence[DonePack]): The steps chosen for the merged tree, one item per pack.
            tree (Path): The root of the tree.

        Returns:
            List[DonePack]: One item per item of ``selected``, in order, its steps empty when the pack runs no
                convention check.
        """
        result = [DonePack(pack=item.pack, steps=self._steps(item, tree)) for item in selected]
        self.logger.info("Selected %d convention steps.", sum(len(item.steps) for item in result))
        return result
