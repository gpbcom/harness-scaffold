from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.model.module.adoption.inference.convention.convention import InferredConvention
from hscaffold.model.module.adoption.inference.convention.evidence.evidence import ConventionEvidence
from hscaffold.module.adoption.inference.secret.secret import SecretFilePattern


class EvidenceCheck:
    """Keeps the conventions whose every evidence exists in the project (BR-F2-02).

    Attributes:
        root (Path): The folder of the project.
        secret (SecretFilePattern): The names of the files that are never evidence (BR-F2-06).
        logger (Logger): The logger of the check.
    """

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the check of one project.

        Args:
            root (Path): The folder of the project.
            logger (Optional[Logger]): The logger of the check.
        """
        self.root = root
        self.secret = SecretFilePattern()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _supports(self, evidence: ConventionEvidence) -> bool:
        """Tell whether an evidence cites a line of a readable file of the project that holds no secret.

        Args:
            evidence (ConventionEvidence): The cited file and line.

        Returns:
            bool: Whether the file and the line exist.

        Notes:
            - A link is judged by its target too, so **a secret file is never read under another name**.
        """
        try:
            root = self.root.resolve()
            target = (root / evidence.path).resolve()
            if not target.is_relative_to(root) or not target.is_file():
                self.logger.debug("The path %r names no file of the project.", evidence.path)
                return False
            if self.secret.matches(evidence.path) or self.secret.matches(target.as_posix()):
                self.logger.debug("The path %r cites a secret file.", evidence.path)
                return False
            with target.open(encoding="utf-8", errors="replace") as file:
                count = sum(1 for _ in file)
        except (OSError, ValueError, RuntimeError) as error:
            self.logger.warning("The path %r cannot be read: %s.", evidence.path, type(error).__name__)
            return False
        self.logger.debug("The path %r has %d lines.", evidence.path, count)
        return 1 <= evidence.line <= count

    ############################
    # Publicly Exposed Methods #
    ############################

    def keep(self, conventions: Sequence[InferredConvention]) -> List[InferredConvention]:
        """Keep the conventions that cite at least one evidence, all of them existing.

        Args:
            conventions (Sequence[InferredConvention]): The conventions of the answer.

        Returns:
            List[InferredConvention]: The kept conventions, in order.
        """
        kept: List[InferredConvention] = []
        for index, convention in enumerate(conventions):
            if not convention.evidence:
                self.logger.warning("Dropped the convention at index %d, which cites no evidence.", index)
                continue
            failing = next((evidence for evidence in convention.evidence if not self._supports(evidence)), None)
            if failing is not None:
                self.logger.warning(
                    "Dropped the convention at index %d, whose evidence %r does not hold.", index, failing.path
                )
                continue
            kept.append(convention)
        self.logger.info("Kept %d conventions with their evidence.", len(kept))
        return kept
