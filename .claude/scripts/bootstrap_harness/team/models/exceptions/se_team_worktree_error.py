from __future__ import annotations

# First-party imports
from bootstrap_harness.team.models.exceptions.se_team_error import SETeamError


class SETeamWorktreeError(SETeamError):
    """Raised when the team's worktrees cannot be created or kept, with the reason."""
