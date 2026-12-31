from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from typing import Awaitable, List, Union

# First-party imports
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck


class DoctorSection(ABC):
    """One section of the doctor report, which builds its own lines."""

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def checks(self) -> Union[List[DoctorCheck], Awaitable[List[DoctorCheck]]]:
        """Check what the section is about.

        Returns:
            Union[List[DoctorCheck], Awaitable[List[DoctorCheck]]]: The lines of the section, awaited when the section
                reaches the network.
        """
