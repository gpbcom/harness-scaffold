from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class DraftCause(StrEnum):
    """Why a statement of a drawn screen is a finding.

    Attributes:
        MISSING_SOURCE: The source it cites does not exist.
        NO_MARK: It is not marked as proposed.
        NO_SOURCE: It cites no source.
        SECTION: It concerns a section of the page.
        UNKNOWN_STATE: It names a state the screen was not found in.
    """

    MISSING_SOURCE = "missing-source"
    NO_MARK = "no-mark"
    NO_SOURCE = "no-source"
    SECTION = "section"
    UNKNOWN_STATE = "unknown-state"


@unique
class DraftOutcome(StrEnum):
    """What the drawing of one screen specification did.

    Attributes:
        PROPOSAL: A proposal was made beside the page.
        REFUSED: The draft was refused.
        SKELETON: Only a skeleton was written.
        UNCHANGED: The page was left as it is.
        UNOWNED: The page was not written by the drawing, so it was not touched.
        WRITTEN: The page was written.
    """

    PROPOSAL = "proposal"
    REFUSED = "refused"
    SKELETON = "skeleton"
    UNCHANGED = "unchanged"
    UNOWNED = "unowned"
    WRITTEN = "written"
