from __future__ import annotations

# First-party imports
from bootstrap_harness.contracts.models.exceptions.se_contract_error import SEContractError


class SEContractFileError(SEContractError, ValueError):
    """Raised when a file the command reads (a contract, a plan, a roles file) cannot be read or is malformed."""
