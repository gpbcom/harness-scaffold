from __future__ import annotations

# First-party imports
from bootstrap_harness.team.models.exceptions.se_team_error import SETeamError


class SETeamIntegrationError(SETeamError):
    """Raised when the integration is refused or cannot run, with the reason for the person or the agent."""
