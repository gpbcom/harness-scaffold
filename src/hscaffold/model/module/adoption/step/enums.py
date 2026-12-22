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
        IMPORTER: Import a BMAD or OpenSpec project into the specifications, only with --from.

    Notes:
        - **The members stay in the order of FL-F2-01: that order is the order of the steps.**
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
    IMPORTER = "importer"
