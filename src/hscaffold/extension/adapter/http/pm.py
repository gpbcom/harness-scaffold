from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.http.client import HttpClient
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)


class ProjectToolClient(HttpClient[SEProjectToolError]):
    """Base class of the HTTP clients of the project-management tools, with their errors.

    Attributes:
        RATE_LIMITED (Type[SEProjectToolError]): The error of a rate limit that outlasts the retries.
        REFUSED (Type[SEProjectToolError]): The error of a refused call.
        UNAUTHORIZED (Type[SEProjectToolError]): The error of a missing or refused token.
        UNREACHABLE (Type[SEProjectToolError]): The error of a tool that does not answer.
    """

    RATE_LIMITED = SEProjectToolRateLimitedError
    REFUSED = SEProjectToolRefusedError
    UNAUTHORIZED = SEProjectToolUnauthorizedError
    UNREACHABLE = SEProjectToolUnreachableError
