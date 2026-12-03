from __future__ import annotations

# First-party imports
from bootstrap_harness.contracts.models.exceptions.se_contract_error import SEContractError


class SEContractTransitionRefusedError(SEContractError):
    """Raised when a contract cannot make the transition asked of it."""
