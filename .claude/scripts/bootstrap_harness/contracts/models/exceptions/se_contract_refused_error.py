from __future__ import annotations

# First-party imports
from bootstrap_harness.contracts.models.exceptions.se_contract_error import SEContractError


class SEContractRefusedError(SEContractError):
    """Raised when no contract can be built: approval label, missing study note, unknown agent or empty commit."""
