from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class AdoptStage(StrEnum):
    """One step of ``adopt``, in the order of the flow.

    Attributes:
        SCAN: Scan the existing project.
        INSTRUCTION: Read the instruction files.
        LINTER: Read the linter configuration.
        PIPELINE: Read the pipeline files.
        INFERENCE: Infer rules the files do not state.
        MERGE: Merge the extracted rules.
        REVIEW: Let the person review the rules.
        INSTALL: Install the harness.
        SCREEN: Find the screens of a running application.
        CAPTURE: Take the screenshots of the running application.
        DRAW: Draw the screen specifications from the code and the screenshots.
        IMPORTER: Import a BMAD or OpenSpec project into the specifications, only with --from.

    Notes:
        - **The members stay in the order of FL-F2-01: that order is the order of the steps.**
        - ``SCREEN`` comes after ``INSTALL``, so that it writes its files only once the adoption is confirmed.
        - ``DRAW`` follows ``CAPTURE``, since it draws from the screenshots.
        - The importer runs only with ``--from``.
    """

    SCAN = "scan"
    INSTRUCTION = "instruction"
    LINTER = "linter"
    PIPELINE = "pipeline"
    INFERENCE = "inference"
    MERGE = "merge"
    REVIEW = "review"
    INSTALL = "install"
    SCREEN = "screen"
    CAPTURE = "capture"
    DRAW = "draw"
    IMPORTER = "importer"
