from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from typing import List

# First-party imports
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck


class DoctorSection(ABC):
    """One section of the doctor report, which builds its own lines."""

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def checks(self) -> List[DoctorCheck]:
        """Check what the section is about.

        Returns:
            List[DoctorCheck]: The lines of the section.
        """
