from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from bootstrap_harness.checks.check_tools import CheckTools


class TouchedScripts:
    """The parts of the verifier's checks the SubagentStop hook reuses: those of ``bootstrap_harness.checks``.

    Attributes:
        scripts (Path): The folder of the harness scripts, ``.claude/scripts``.
        notes (List[str]): The notes for the person, in the order they arise: the hook prints them on stderr.
        logger (Logger): Logger instance.

    Notes:
        The hook loaded ``checks.py`` by its path before the script was converted (TKT-33), and skipped the checks
        that needed it when it could not be loaded. The classes are imported now, from the checkout the hook runs
        from, as the script was read from it.
    """

    def __init__(self, scripts: Path, notes: List[str], logger: Optional[Logger] = None) -> None:
        """Create the access to the parts of the checks.

        Args:
            scripts (Path): The folder of the harness scripts, ``.claude/scripts``.
            notes (List[str]): The notes for the person, shared with the other parts of the hook.
            logger (Optional[Logger]): Logger instance.
        """
        self.scripts = scripts
        self.notes = notes
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def load_checks(self) -> Optional[CheckTools]:
        """Return the parts of the verifier's checks.

        Returns:
            Optional[CheckTools]: The parts, always given now that they are imported.
        """
        return CheckTools()
