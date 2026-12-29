from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ArtefactKind(StrEnum):
    """The kinds of artefact a release builds.

    Attributes:
        ARCHIVE (str): An archive of files of the project.
        BINARY (str): The files a command makes.
        IMAGE (str): A container image.
        PACKAGE (str): A package built by a language pack.
    """

    ARCHIVE = "archive"
    BINARY = "binary"
    IMAGE = "image"
    PACKAGE = "package"
