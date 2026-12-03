from __future__ import annotations

# First-party imports
from bootstrap_harness.team.models.exceptions.se_team_error import SETeamError


class SETeamRecordError(SETeamError):
    """Raised when the team record of a ticket is missing or invalid."""
