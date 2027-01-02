from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.layout.backend_layout import BackendLayout


class EnvironmentFailures:
    """The judgement of a failed check: the environment's fault (a missing tool or module), or the code's.

    Attributes:
        NOT_FOUND_CODE (int): The exit code of a command that is not installed.
        ENVIRONMENT_MARKERS (Tuple[str, ...]): Output that only a broken environment prints.
        MISSING_MODULE (re.Pattern[str]): The error of a module that cannot be imported.
        repository (Path): The repository of the checks, whose own modules are never the environment's fault.
        logger (Logger): Logger instance.

    Notes:
        - A failure caused by the environment cannot be repaired by the fixer agents, so the run stops and the person
          fixes the environment (TKT-6).
        - A missing module is the environment's fault only when it is not the project's own code: ``No module
          named 'tests.api'`` or ``'erp_sales'`` is a wrong import or a wrong path in the ticket, which its owner
          fixes (L-28).
        - The clean tree holds only the ticket's files, so a module of the project that exists in the main checkout is
          a wrong import or a missing file of the ticket, never the environment (L-34 c).
        - ``uv run`` prints ``Failed to spawn`` and exits with 2 for a tool missing from the project's environment,
          such as ``mkdocs`` for the site checks: it is a missing tool, as exit code 127 is (L-225).
    """

    NOT_FOUND_CODE: ClassVar[int] = 127
    ENVIRONMENT_MARKERS: ClassVar[Tuple[str, ...]] = (
        "command not found",
        "Cannot connect to the Docker daemon",
        "failed to download vulnerability DB",
        "Failed to spawn: `",
    )
    MISSING_MODULE: ClassVar[re.Pattern[str]] = re.compile(r"No module named '([^']+)'")

    def __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the judgement.

        Args:
            repository (Optional[Path]): The repository of the checks. Defaults to the one of this package.
            logger (Optional[Logger]): Logger instance.
        """
        self.repository = repository if repository is not None else CheckRepository.ROOT
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def first_party(self, module: str, root: Optional[Path] = None) -> bool:
        """Tell whether a module name belongs to the repository: its tests, or one of its Python packages (D438).

        Args:
            module (str): The module name.
            root (Optional[Path]): The tree to look in, the repository of this package by default.

        Returns:
            bool: True for a module of the repository.
        """
        where = root if root is not None else CheckRepository.ROOT
        top = module.split(".")[0]
        if top in ("tests", "conftest") or (where / top).exists() or (where / "src" / top).exists():
            self.logger.debug("%s is a module of the repository.", top)
            return True
        found = any((where / folder / "src" / top).exists() for folder in BackendLayout(where).package_folders())
        self.logger.debug("%s is %s a package of the repository.", top, "" if found else "not")
        return found

    def environment_failure(self, code: int, out: str, root: Optional[Path] = None) -> bool:
        """Tell whether a failed check comes from the environment (a missing tool or third-party module), not the code.

        Args:
            code (int): The exit code of the check.
            out (str): Its output.
            root (Optional[Path]): The tree it ran in, the repository of this package by default.

        Returns:
            bool: True when the environment is at fault.
        """
        where = root if root is not None else CheckRepository.ROOT
        if code == self.NOT_FOUND_CODE or any(marker in out for marker in self.ENVIRONMENT_MARKERS):
            self.logger.debug("The check failed on a missing tool, with exit code %d.", code)
            return True
        missing = self.MISSING_MODULE.findall(out)
        environment = bool(missing) and not any(
            self.first_party(name, where) or self.first_party(name, self.repository) for name in missing
        )
        self.logger.debug(
            "The check names %d missing modules: the environment is at fault: %s.", len(missing), environment
        )
        return environment
