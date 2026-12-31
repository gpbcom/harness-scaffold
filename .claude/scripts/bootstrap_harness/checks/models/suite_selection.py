from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import Tuple

# First-party imports
from bootstrap_harness.checks.selection.suite_mode import SuiteMode
from bootstrap_harness.models.json_types import JsonTypes


@dataclass(frozen=True)
class SuiteSelection:
    """The tests and files one run of the done check judges: the whole suite, or a selection of it (TKT-6).

    Attributes:
        mode (SuiteMode): ``full`` or ``selected``.
        reason (str): Why the run is full (the fallback met), or what the selection was made from.
        files (Tuple[str, ...]): The files the selection is made for: those changed since the last full run, and
            those that failed since it. Empty for a full run.
        engine_tests (Tuple[str, ...]): The test paths of CI's engine job the selection runs.
        harness_tests (Tuple[str, ...]): The test paths of CI's harness job the selection runs.
        mypy_files (Tuple[str, ...]): The files mypy checks: the changed engine files and the files that import them.
        wide (Tuple[str, ...]): The changed modules imported by more than one package, which call for one more full
            run before the person's code review.
    """

    mode: SuiteMode
    reason: str
    files: Tuple[str, ...] = ()
    engine_tests: Tuple[str, ...] = ()
    harness_tests: Tuple[str, ...] = ()
    mypy_files: Tuple[str, ...] = ()
    wide: Tuple[str, ...] = ()

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def selected(self) -> bool:
        """Tell whether the run judges a selection rather than the whole suite.

        Returns:
            bool: True for ``SuiteMode.SELECTED``.
        """
        return self.mode == SuiteMode.SELECTED

    def to_json(self) -> JsonTypes.Object:
        """Write the selection as the verdict names it.

        Returns:
            JsonTypes.Object: ``mode``, ``reason``, the selected ``tests``, ``files``, ``mypy`` and ``wide``.
        """
        return {
            "mode": self.mode.value,
            "reason": self.reason,
            "tests": [*self.engine_tests, *self.harness_tests],
            "files": list(self.files),
            "mypy": list(self.mypy_files),
            "wide": list(self.wide),
        }
