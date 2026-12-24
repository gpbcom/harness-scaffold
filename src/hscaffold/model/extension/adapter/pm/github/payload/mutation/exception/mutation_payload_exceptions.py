from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMutationPayloadException(SEInvalidModelException):
    """Exception raised when an invalid MutationPayload is provided."""


class SEMutationPayloadInvalidClientMutationId(SEInvalidMutationPayloadException):
    """Exception raised when an invalid ``client_mutation_id`` is provided."""
