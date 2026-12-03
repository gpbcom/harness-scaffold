from __future__ import annotations

# First-party imports
from bootstrap_harness.team.models.exceptions.se_team_error import SETeamError


class SETeamGitError(SETeamError):
    """Raised when git is not installed or a git command fails."""
