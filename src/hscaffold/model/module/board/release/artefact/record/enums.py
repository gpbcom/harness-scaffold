from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ArtefactState(StrEnum):
    """Where a built file of a release stands.

    Attributes:
        ATTACHED: The file is attached to the release.
        BUILT: The file is built.
        FAILED: The step on the file failed.
        PUBLISHED: The file is published.
    """

    ATTACHED = "attached"
    BUILT = "built"
    FAILED = "failed"
    PUBLISHED = "published"


@unique
class PublicationDecision(StrEnum):
    """What is decided about the publication of a built file.

    Attributes:
        PUBLISH: The file is published.
        REFUSE: The publication is refused.
        SKIP: The publication is skipped.
    """

    PUBLISH = "publish"
    REFUSE = "refuse"
    SKIP = "skip"
