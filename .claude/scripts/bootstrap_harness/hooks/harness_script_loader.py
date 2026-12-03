from __future__ import annotations

# Standard library imports
import importlib.util
import sys
from logging import Logger, getLogger
from pathlib import Path
from types import ModuleType
from typing import Optional

# First-party imports
from bootstrap_harness.hooks.models.exceptions import SEHookScriptUnloadableError


class HarnessScriptLoader:
    """The loading of a harness script that a hook reads by its path: ``checks.py``, ``ticket_tree.py``...

    Attributes:
        logger (Logger): Logger instance.

    Notes:
        - The hooks read scripts not yet converted to ``bootstrap_harness`` (TKT-33) by their path, as they did before,
          so that they keep the code of the checkout they run from.
        - **A failure is logged at ``INFO``, not ``ERROR``**: every hook that loads a script reports the failure
          itself, or lets the call through by design, and its stderr at the default log level stays its own.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the loader.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def load(self, path: Path, name: str, register: bool = False) -> ModuleType:
        """Load a script as a module, under a name of its own.

        Args:
            path (Path): The script.
            name (str): The name of the module.
            register (bool): Whether the module is put in ``sys.modules`` under its name before it runs.

        Returns:
            ModuleType: The loaded module.

        Raises:
            SEHookScriptUnloadableError: When no loader exists for the path.
            OSError: When the script cannot be read.
            SyntaxError: When the script is not valid Python.
        """
        spec = importlib.util.spec_from_file_location(name, path)
        if spec is None or spec.loader is None:
            refusal = SEHookScriptUnloadableError(f"Cannot load {path}.")
            self.logger.error("%s", refusal)
            raise refusal
        module = importlib.util.module_from_spec(spec)
        if register:
            sys.modules[name] = module
        spec.loader.exec_module(module)
        self.logger.debug("Loaded %s as %s.", path.name, name)
        return module
