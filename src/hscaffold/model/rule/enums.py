from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class EnforcerKind(StrEnum):
    """Kind of thing that enforces a rule.

    Attributes:
        AGENT: An agent's reading of the rule, which is no enforcement on its own.
        CI: A continuous integration job.
        HOOK: A hook that runs by itself.
        SCRIPT: A script that fails when the rule is broken.
        TEST: A test that fails when the rule is broken.
        WORKFLOW: A workflow that applies the rule.
    """

    AGENT = "agent"
    CI = "ci"
    HOOK = "hook"
    SCRIPT = "script"
    TEST = "test"
    WORKFLOW = "workflow"

    @property
    def is_reading(self) -> bool:
        """Tell whether this kind is only an agent's reading.

        Returns:
            bool: ``True`` for ``AGENT`` only.
        """
        return self is EnforcerKind.AGENT


@unique
class FindingKind(StrEnum):
    """Kind of gap that the check of the rules reports.

    Attributes:
        ENTRY_UNKNOWN: An enforcement entry names a rule that the index does not hold.
        FIX_MISSING: A gap was closed without its fix recorded.
        PAGE_MISSING: A rule has no page.
        PAGE_PART_MISSING: A rule's page lacks its Rule, Why or Check part.
        PAGE_UNLISTED: A page matches no entry of the index.
        PATH_NOT_FOUND: An enforcer's path does not exist.
        READING_ONLY: A rule is enforced by an agent's reading only.
        RULE_MISSING: A rule has no entry in the enforcement file.
        STATEMENT_TOO_LONG: An entry's statement runs past its limit.
        TEST_MISSING: A rule has no test among its enforcers.
        TEST_NOT_PROVING: A test enforcer does not prove the rule.
        TEST_NOT_REGISTERED: A test enforcer is not registered.
        UNENFORCED: A rule has no enforcer.
    """

    ENTRY_UNKNOWN = "entry-unknown"
    FIX_MISSING = "fix-missing"
    PAGE_MISSING = "page-missing"
    PAGE_PART_MISSING = "page-part-missing"
    PAGE_UNLISTED = "page-unlisted"
    PATH_NOT_FOUND = "path-not-found"
    READING_ONLY = "reading-only"
    RULE_MISSING = "rule-missing"
    STATEMENT_TOO_LONG = "statement-too-long"
    TEST_MISSING = "test-missing"
    TEST_NOT_PROVING = "test-not-proving"
    TEST_NOT_REGISTERED = "test-not-registered"
    UNENFORCED = "unenforced"

    @property
    def words(self) -> str:
        """Return the value as words.

        Returns:
            str: The value with each hyphen replaced by a space.
        """
        return self.value.replace("-", " ")
