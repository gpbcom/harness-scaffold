from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Tuple

# First-party imports
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckStatus
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.module.setup.check.verification.exception import SESetupVerificationProblems


class SetupVerification:
    """Verify what the setup generated with the checks of ``hscaffold doctor``.

    Attributes:
        roots (ScopeRoots): The project and home folders to check.
        engine_version (str): The version of the engine that generated the files.
        lookup (AdapterLookup): The tool probes, ``AdapterLookup()`` when none is given.
        logger (Logger): The logger of the verification.

    Notes:
        - It is the verify step of the generation (UC-F1-07, step 7 and error flow 7).
        - ``verify`` writes and prints nothing.
        - It leaves the Git host out: the files hold no credential, and the setup reads none.
    """

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: str,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the verification.

        Args:
            roots (ScopeRoots): The project and home folders to check.
            engine_version (str): The version of the engine that generated the files.
            lookup (Optional[AdapterLookup]): The tool probes, ``AdapterLookup()`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.roots = roots
        self.engine_version = engine_version
        self.lookup = lookup if lookup else AdapterLookup()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self, diagnostic: Diagnostic) -> List[Tuple[str, str]]:
        """List the problems of a diagnostic with their fixes.

        Args:
            diagnostic (Diagnostic): The diagnostic to read.

        Returns:
            List[Tuple[str, str]]: The usage error first when set, then each failed check, as problem and fix.
        """
        found: List[Tuple[str, str]] = []
        if diagnostic.usage_error:
            found.append((diagnostic.usage_error, diagnostic.usage_fix or ""))
        for check in diagnostic.checks:
            if check.status == CheckStatus.FAIL:
                found.append((f"{check.subject}: {check.detail}", check.fix or ""))
        self.logger.debug("Found %d problems.", len(found))
        return found

    def check(self, diagnostic: Diagnostic) -> None:
        """Raise when the diagnostic holds any problem.

        Args:
            diagnostic (Diagnostic): The diagnostic to check.

        Raises:
            SESetupVerificationProblems: If the diagnostic holds one problem or more.
        """
        count = len(self.problems(diagnostic))
        if count == 0:
            self.logger.debug("The generated files hold no problem.")
            return
        noun = "problem" if count == 1 else "problems"
        self.logger.error("hscaffold doctor found %d %s.", count, noun)
        raise SESetupVerificationProblems(
            f"hscaffold doctor found {count} {noun}.",
            "Fix the problems listed, then run hscaffold doctor.",
        )

    async def verify(self) -> Diagnostic:
        """Run the checks of ``hscaffold doctor`` on both scopes.

        Returns:
            Diagnostic: The diagnostic of the generated files.
        """
        self.logger.debug("Verifying the generated files in %s.", self.roots.project)
        diagnostic = await Doctor(self.roots, self.engine_version, lookup=self.lookup, git_host=False).diagnose()
        self.logger.info("Verified the generated files.")
        return diagnostic
