from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.enums import EnforcerKind, FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.lesson.enums import LessonStatus
from hscaffold.model.module.rule.lesson.lesson import Lesson
from hscaffold.module.rule.enforcer.registry.file import EnforcementRegistryFile
from hscaffold.module.rule.exception import SERuleRegistryUnreadableError


class LessonProof:
    """What a closed lesson must have: its fix, a test that exists and a rule that lists it.

    Attributes:
        root (Path): The folder of the project.
        registry (EnforcementRegistryFile): The reader of the enforcement registry.
        logger (Logger): The logger of the class.

    Notes:
        - It reads only and never writes.
    """

    def __init__(
        self, root: Path, registry: Optional[EnforcementRegistryFile] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the proof.

        Args:
            root (Path): The folder of the project.
            registry (Optional[EnforcementRegistryFile]): The reader of the registry, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.registry = registry if registry else EnforcementRegistryFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _listed_tests(self, rules: List[str], settings: RulesConfig) -> List[str]:
        """Read the paths of the tests that the registry lists for some rules.

        Args:
            rules (List[str]): The IDs of the rules.
            settings (RulesConfig): The settings of the rules.

        Returns:
            List[str]: The paths of their ``test`` enforcers, none when the registry does not exist.

        Raises:
            SERuleRegistryUnreadableError: If the registry exists and cannot be read.
        """
        try:
            registry = self.registry.load(self.root / settings.registry_path)
        except SETextFileUnreadable as error:
            self.logger.error("The registry %s cannot be read.", settings.registry_path)
            raise SERuleRegistryUnreadableError(
                f"Registry {settings.registry_path} cannot be read.", "Fix the registry file."
            ) from error
        paths = [
            enforcer.path
            for rule_id in rules
            for enforcer in registry.enforcers(rule_id)
            if enforcer.kind is EnforcerKind.TEST and enforcer.path is not None
        ]
        self.logger.debug("The registry lists %d tests for %d rules.", len(paths), len(rules))
        return paths

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self, lesson: Lesson, settings: RulesConfig) -> List[RuleFinding]:
        """Report what a closed lesson lacks of its proof.

        Args:
            lesson (Lesson): The lesson.
            settings (RulesConfig): The settings of the rules.

        Returns:
            List[RuleFinding]: One finding for each gap, none when the lesson is not closed or lacks nothing.

        Raises:
            SERuleRegistryUnreadableError: If the registry exists and cannot be read.
        """
        if lesson.status is not LessonStatus.CLOSED:
            self.logger.debug("Lesson %s is not closed and needs no proof.", lesson.ident)
            return []
        gaps: List[str] = []
        if not lesson.fix:
            gaps.append("has no fix")
        if not lesson.tests:
            gaps.append("names no test")
        if not lesson.rules:
            gaps.append("names no rule")
        existing = [test for test in lesson.tests if (self.root / test).is_file()]
        gaps.extend(f"names the test {test}, which does not exist" for test in lesson.tests if test not in existing)
        listed = self._listed_tests(lesson.rules, settings)
        gaps.extend(
            f"names the test {test}, which none of its rules lists as a test enforcer"
            for test in existing
            if test not in listed
        )
        if gaps:
            self.logger.warning("Lesson %s lacks %d parts of its proof.", lesson.ident, len(gaps))
        else:
            self.logger.debug("Lesson %s has its proof.", lesson.ident)
        return [
            RuleFinding(
                kind=FindingKind.LESSON_PROOF_MISSING,
                subject=f"{lesson.ident} {gap}.",
                file=settings.lessons_file,
            )
            for gap in gaps
        ]
