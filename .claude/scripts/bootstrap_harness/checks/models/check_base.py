from __future__ import annotations

# Standard library imports
from dataclasses import dataclass


@dataclass(frozen=True)
class CheckBase:
    """The commits a ticket's own changes are checked on: the shared branch's, and ``origin/develop`` (TKT-6).

    Attributes:
        head (str): The commit of the shared branch, ``HEAD`` of the checkout.
        develop (str): The commit of ``origin/develop``, fetched, empty when there is none to check onto.
        merge_base (str): The merge base of ``head`` and ``develop``, empty when there is none.
        reason (str): Why the checks fall back to ``head`` alone, empty when they check onto ``develop``.
    """

    head: str
    develop: str
    merge_base: str
    reason: str

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def ahead(self) -> bool:
        """Tell whether ``origin/develop`` holds commits the shared branch lacks, so the change is merged onto it.

        Returns:
            bool: True when ``develop`` is known and is not already part of ``head``.
        """
        return bool(self.develop) and not self.reason and self.develop != self.merge_base
