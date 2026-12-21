from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPersonaInventoryException(SEInvalidModelException):
    """Exception raised when an invalid PersonaInventory is provided."""


class SEPersonaInventoryInvalidChecksum(SEInvalidPersonaInventoryException):
    """Exception raised when an invalid ``checksum`` is provided."""


class SEPersonaInventoryInvalidPersonas(SEInvalidPersonaInventoryException):
    """Exception raised when an invalid ``personas`` is provided."""
