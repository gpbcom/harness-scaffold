from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class HttpMethod(StrEnum):
    """The methods of an HTTP request.

    Attributes:
        DELETE (str): Removes a resource.
        GET (str): Reads a resource.
        HEAD (str): Reads the headers of a resource only.
        PATCH (str): Changes a part of a resource.
        POST (str): Sends data to a resource.
        PUT (str): Writes a resource.
    """

    DELETE = "delete"
    GET = "get"
    HEAD = "head"
    PATCH = "patch"
    POST = "post"
    PUT = "put"
