from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod

# First-party imports
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot


class ProgressSource(ABC):
    """What the progress report reads of the journal of a run."""

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def read(self) -> RunSnapshot:
        """Read the run as the journal says now.

        Returns:
            RunSnapshot: The run, its waves, its agents and its integrated tasks.

        Raises:
            SEProgressSourceError: When the journal cannot be read.
        """
