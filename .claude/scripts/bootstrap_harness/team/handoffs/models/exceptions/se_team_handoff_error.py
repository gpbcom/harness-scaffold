from __future__ import annotations

# First-party imports
from bootstrap_harness.team.models.exceptions.se_team_error import SETeamError


class SETeamHandoffError(SETeamError):
    """Raised when a handoff cannot be submitted or read."""
