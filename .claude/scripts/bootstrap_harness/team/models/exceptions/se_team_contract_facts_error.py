from __future__ import annotations

# First-party imports
from bootstrap_harness.team.models.exceptions.se_team_error import SETeamError


class SETeamContractFactsError(SETeamError):
    """Raised when the facts of a work contract cannot be read or are not usable."""
