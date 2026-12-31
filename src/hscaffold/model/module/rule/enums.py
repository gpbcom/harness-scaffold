from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class EnforcerKind(StrEnum):
    """Kind of thing that enforces a rule.

    Attributes:
        AGENT: An agent's reading of the rule, which is no enforcement on its own.
        CI: A continuous integration job.
        COMMAND: A tool the engine runs on each file, whose findings it reads.
        HOOK: A hook that runs by itself.
        PATTERN: A text or path pattern that must not, or must, appear.
        REVIEW: A review by a person or an agent, which is only a reading.
        SCRIPT: A script that fails when the rule is broken.
        STRUCTURE: A query on the syntax tree of the files, whose path is the query file.
        TEST: A test that fails when the rule is broken.
        WORKFLOW: A workflow that applies the rule.
    """

    AGENT = "agent"
    CI = "ci"
    COMMAND = "command"
    HOOK = "hook"
    PATTERN = "pattern"
    REVIEW = "review"
    SCRIPT = "script"
    STRUCTURE = "structure"
    TEST = "test"
    WORKFLOW = "workflow"

    @property
    def is_reading(self) -> bool:
        """Tell whether this kind is only an agent's reading.

        Returns:
            bool: ``True`` for ``AGENT`` and ``REVIEW`` only.
        """
        match self:
            case EnforcerKind.AGENT | EnforcerKind.REVIEW:
                return True
            case _:
                return False

    @property
    def needs_path(self) -> bool:
        """Tell whether an enforcer of this kind names a file.

        Returns:
            bool: ``False`` for ``COMMAND`` and ``PATTERN``, ``True`` for every other kind.
        """
        match self:
            case EnforcerKind.COMMAND | EnforcerKind.PATTERN:
                return False
            case _:
                return True


@unique
class FindingKind(StrEnum):
    """Kind of gap that the check of the rules reports.

    Attributes:
        BACKLOG_OPEN: A file is left in the backlog of a rule that is an error.
        BROKEN_EXAMPLE_PASSES: A broken example of a rule passes its enforcer.
        BUDGET_CAP_EXCEEDED: What every session loads is strictly above the documented cap of a chosen tool.
        BUDGET_FILE_MISSING: A file that the byte budget counts does not exist.
        BUDGET_FILE_UNREADABLE: A file that the byte budget counts cannot be read.
        BUDGET_INDEX_EXCEEDED: The index is strictly above its byte limit.
        BUDGET_REASON_MISSING: A budget limit was raised without a reason.
        BUDGET_SESSION_EXCEEDED: What every session loads is strictly above its byte limit.
        CLEAN_EXAMPLE_FLAGGED: A clean example of a rule is flagged by its enforcer.
        ENFORCER_UNRUNNABLE: An enforcer cannot be run.
        ENTRY_UNKNOWN: An enforcement entry names a rule that the index does not hold.
        EXAMPLES_MISSING: A rule has no broken and clean examples.
        FIX_MISSING: A gap was closed without its fix recorded.
        ICON_MISSING: A generated document misses an icon of the icon list.
        LESSON_CITATION_UNKNOWN: A file cites a lesson that the lessons page does not hold.
        LESSON_ID_REPEATED: Two lessons of the lessons page share one id.
        LESSON_PAGE_RESHAPED: The lessons page was changed otherwise than by its command.
        LESSON_PAGE_UNREADABLE: The lessons page cannot be read.
        LESSON_PART_MISSING: A lesson lacks one of its parts.
        LESSON_PROOF_MISSING: A closed lesson lacks its proof.
        PACK_INVALID: A chosen rule pack has a pin, a stored copy or an engine range that is not valid.
        PAGE_MISSING: A rule has no page.
        PAGE_PART_MISSING: A rule's page lacks its Rule, Why or Check part.
        PAGE_UNLISTED: A page matches no entry of the index.
        PATH_NOT_FOUND: An enforcer's path does not exist.
        READING_ONLY: A rule is enforced by an agent's reading only.
        RULE_BROKEN: A file outside the backlog breaks the rule.
        RULE_FILE_INVALID: A rule file cannot be read as a rule.
        RULE_MISSING: A rule has no entry in the enforcement file.
        RULE_OFF_PRESENT: A rule turned off still has its page, entry or enforcer.
        STATEMENT_TOO_LONG: An entry's statement runs past its limit.
        TEST_MISSING: A rule has no test among its enforcers.
        TEST_NOT_PROVING: A test enforcer does not prove the rule.
        TEST_NOT_REGISTERED: A test enforcer is not registered.
        UNENFORCED: A rule has no enforcer.
    """

    BACKLOG_OPEN = "backlog-open"
    BROKEN_EXAMPLE_PASSES = "broken-example-passes"
    BUDGET_CAP_EXCEEDED = "budget-cap-exceeded"
    BUDGET_FILE_MISSING = "budget-file-missing"
    BUDGET_FILE_UNREADABLE = "budget-file-unreadable"
    BUDGET_INDEX_EXCEEDED = "budget-index-exceeded"
    BUDGET_REASON_MISSING = "budget-reason-missing"
    BUDGET_SESSION_EXCEEDED = "budget-session-exceeded"
    CLEAN_EXAMPLE_FLAGGED = "clean-example-flagged"
    ENFORCER_UNRUNNABLE = "enforcer-unrunnable"
    ENTRY_UNKNOWN = "entry-unknown"
    EXAMPLES_MISSING = "examples-missing"
    FIX_MISSING = "fix-missing"
    ICON_MISSING = "icon-missing"
    LESSON_CITATION_UNKNOWN = "lesson-citation-unknown"
    LESSON_ID_REPEATED = "lesson-id-repeated"
    LESSON_PAGE_RESHAPED = "lesson-page-reshaped"
    LESSON_PAGE_UNREADABLE = "lesson-page-unreadable"
    LESSON_PART_MISSING = "lesson-part-missing"
    LESSON_PROOF_MISSING = "lesson-proof-missing"
    PACK_INVALID = "pack-invalid"
    PAGE_MISSING = "page-missing"
    PAGE_PART_MISSING = "page-part-missing"
    PAGE_UNLISTED = "page-unlisted"
    PATH_NOT_FOUND = "path-not-found"
    READING_ONLY = "reading-only"
    RULE_BROKEN = "rule-broken"
    RULE_FILE_INVALID = "rule-file-invalid"
    RULE_MISSING = "rule-missing"
    RULE_OFF_PRESENT = "rule-off-present"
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

    @property
    def is_question(self) -> bool:
        """Tell whether this finding asks for something to be written.

        Returns:
            bool: ``True`` for ``EXAMPLES_MISSING`` only.
        """
        return self is FindingKind.EXAMPLES_MISSING


@unique
class RuleSeverity(StrEnum):
    """How serious a broken rule is.

    Attributes:
        ERROR: A break that fails the check.
        WARNING: A break that is reported and does not fail the check.
    """

    ERROR = "error"
    WARNING = "warning"
