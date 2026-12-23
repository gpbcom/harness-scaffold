from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import Field, JsonValue, ValidationError, ValidationInfo, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.bug.enums import BugState
from hscaffold.model.module.qa.bug.exception import (
    SEBugReportCredential,
    SEBugReportFingerprintMismatch,
    SEBugReportInvalidActual,
    SEBugReportInvalidEvidence,
    SEBugReportInvalidExpected,
    SEBugReportInvalidFingerprint,
    SEBugReportInvalidImpact,
    SEBugReportInvalidIntermittent,
    SEBugReportInvalidKind,
    SEBugReportInvalidOccurrences,
    SEBugReportInvalidPersona,
    SEBugReportInvalidQuote,
    SEBugReportInvalidRemote,
    SEBugReportInvalidReplay,
    SEBugReportInvalidReplays,
    SEBugReportInvalidRuleRefs,
    SEBugReportInvalidScenario,
    SEBugReportInvalidScript,
    SEBugReportInvalidSeverity,
    SEBugReportInvalidSpecRefs,
    SEBugReportInvalidState,
    SEBugReportInvalidSteps,
    SEBugReportNoImpact,
    SEBugReportNoQuote,
    SEBugReportNoScript,
    SEBugReportNoSeverity,
    SEBugReportNoSpecRefs,
    SEBugReportReplayMismatch,
    SEBugReportUnknownSpecRef,
)
from hscaffold.model.module.qa.bug.occurrence.exception import SEInvalidBugOccurrenceException
from hscaffold.model.module.qa.bug.occurrence.occurrence import BugOccurrence
from hscaffold.model.module.qa.bug.replay.exception import SEInvalidBugReplayException
from hscaffold.model.module.qa.bug.replay.replay import BugReplay
from hscaffold.model.module.qa.enums import FindingKind, Impact, Severity
from hscaffold.model.module.qa.model import QaModel


class BugReport(QaModel):
    """One finding of a persona, with what is needed to replay it.

    Attributes:
        FINGERPRINT_PATTERN (ClassVar[str]): The pattern of a fingerprint, a kind prefix and 16 hexadecimal digits.
        QUOTE_WORDS_MAX (ClassVar[int]): The most words a quotation of the specifications may hold.
        EVERY_PERSONA (ClassVar[str]): The persona value of a finding that concerns every persona.
        PREFIXES (ClassVar[Dict[FindingKind, Tuple[str, ...]]]): The fingerprint prefixes each kind accepts.
        CREDENTIAL_PATTERNS (ClassVar[Tuple[str, ...]]): What a token, a cookie or an authorisation header looks like.
        fingerprint (str): The fingerprint, a kind prefix, a dash and 16 hexadecimal digits.
        kind (FindingKind): The kind of finding.
        severity (Optional[Severity]): The severity, for a bug.
        impact (Optional[Impact]): The impact on the persona, for a usability issue.
        persona (str): The slug of the persona that found it, or ``*`` for every persona.
        spec_refs (List[str]): The IDs of the specification pages the bug contradicts.
        quote (Optional[str]): A quotation of at most 25 words of the specification.
        expected (str): What the specification says should happen.
        actual (str): What happened.
        steps (List[str]): The steps that reproduce it, at least one.
        script (Optional[str]): The relative path, with ``/``, of the script that reproduces it.
        scenario (str): The name of the scenario the persona played.
        rule_refs (List[str]): The IDs of the rules the scenario relies on, at least one.
        evidence (List[str]): The links of the evidence, relative paths with ``/`` or HTTP and HTTPS addresses.
        intermittent (bool): Whether the bug happens only some of the time.
        occurrences (List[BugOccurrence]): The runs that saw it, at least one.
        remote (Optional[str]): The ID of the issue in the tracker, if one exists.
        replay (str): The command that replays it, which names the fingerprint.
        state (BugState): The state of the bug in its life cycle.
        replays (List[BugReplay]): The dated replays of the finding, oldest first.
    """

    FINGERPRINT_PATTERN: ClassVar[str] = r"^(bug|ux|amb|td)-[0-9a-f]{16}$"
    QUOTE_WORDS_MAX: ClassVar[int] = 25
    EVERY_PERSONA: ClassVar[str] = "*"
    PREFIXES: ClassVar[Dict[FindingKind, Tuple[str, ...]]] = {
        FindingKind.BUG: ("bug",),
        FindingKind.USABILITY_ISSUE: ("ux",),
        FindingKind.AMBIGUITY: ("amb",),
        FindingKind.TEST_DEFECT: ("td",),
        FindingKind.NOT_YET_DELIVERED: ("bug", "ux", "amb", "td"),
    }
    CREDENTIAL_PATTERNS: ClassVar[Tuple[str, ...]] = (
        r"(?i:\b(?:proxy-)?authorization\s*:\s*\S+)",
        r"\bBearer\s+[A-Za-z0-9._~+/=-]{16,}",
        r"(?i:\b(?:set-)?cookie\s*:\s*[^\s=;]+=\S+)",
        r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+",
        r"\b(?:gh[pousr]_|github_pat_|glpat-|xox[a-z]-|sk-)[A-Za-z0-9_-]{16,}",
        r"\bAKIA[A-Z0-9]{16,}",
        r"(?i:\b(?:access-token|token|api-key|session-id)=[^\s&]{8,})",
    )

    fingerprint: str = Field(description="The fingerprint, a kind prefix, a dash and 16 hexadecimal digits.")
    kind: FindingKind = Field(description="The kind of finding.")
    severity: Optional[Severity] = Field(default=None, description="The severity, for a bug.")
    impact: Optional[Impact] = Field(default=None, description="The impact on the persona, for a usability issue.")
    persona: str = Field(description="The slug of the persona that found it, or ``*`` for every persona.")
    spec_refs: List[str] = Field(
        default_factory=list, description="The IDs of the specification pages the bug contradicts."
    )
    quote: Optional[str] = Field(default=None, description="A quotation of at most 25 words of the specification.")
    expected: str = Field(description="What the specification says should happen.")
    actual: str = Field(description="What happened.")
    steps: List[str] = Field(description="The steps that reproduce it, at least one.")
    script: Optional[str] = Field(
        default=None, description="The relative path, with ``/``, of the script that reproduces it."
    )
    scenario: str = Field(description="The name of the scenario the persona played.")
    rule_refs: List[str] = Field(description="The IDs of the rules the scenario relies on, at least one.")
    evidence: List[str] = Field(
        description="The links of the evidence, relative paths with ``/`` or HTTP and HTTPS addresses."
    )
    intermittent: bool = Field(default=False, description="Whether the bug happens only some of the time.")
    occurrences: List[BugOccurrence] = Field(description="The runs that saw it, at least one.")
    remote: Optional[str] = Field(default=None, description="The ID of the issue in the tracker, if one exists.")
    replay: str = Field(description="The command that replays it, which names the fingerprint.")
    state: BugState = Field(description="The state of the bug in its life cycle.")
    replays: List[BugReplay] = Field(
        default_factory=list, description="The dated replays of the finding, oldest first."
    )

    ############################
    # Internal Helpers Methods #
    ############################

    @staticmethod
    def _holds_credential(value: JsonValue) -> bool:
        """Tell whether a raw value, or something nested in it, looks like a credential.

        Args:
            value (JsonValue): The raw value.

        Returns:
            bool: ``True`` when a string matches one of ``CREDENTIAL_PATTERNS``.
        """
        if isinstance(value, str):
            return any(re.search(pattern, value) for pattern in BugReport.CREDENTIAL_PATTERNS)
        if isinstance(value, dict):
            return any(BugReport._holds_credential(item) for item in value.values())
        if isinstance(value, (list, tuple)):
            return any(BugReport._holds_credential(item) for item in value)
        return False

    ############################
    # Publicly Exposed Methods #
    ############################

    @model_validator(mode="before")
    def validate_credentials(cls, data: JsonValue) -> JsonValue:
        """Check that no string of the raw data looks like a credential.

        Args:
            data (JsonValue): The raw data.

        Returns:
            JsonValue: The data, unchanged.

        Raises:
            SEBugReportCredential: If a string looks like a token, a cookie or an authorisation header.

        Notes:
            - **The message names the key and never the value.**
        """
        if not isinstance(data, dict):
            return data
        for name, item in data.items():
            if cls._holds_credential(item):
                key = str(name).replace("_", "-")
                raise SEBugReportCredential(
                    f"Invalid {key}: it holds what looks like a credential.",
                    "Remove the token, the cookie or the authorisation header from the report.",
                )
        return data

    @field_validator("fingerprint", mode="before")
    def validate_fingerprint(cls, value: JsonValue) -> str:
        """Check that ``fingerprint`` has its form and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEBugReportInvalidFingerprint: If the value is no string or has not its form.
        """
        text = cls._matching(value, cls.FINGERPRINT_PATTERN)
        if text is None:
            raise SEBugReportInvalidFingerprint(
                f"Invalid fingerprint: {value!r}.",
                "Must match ``bug-``, ``ux-``, ``amb-`` or ``td-`` and 16 lower-case hexadecimal digits.",
            )
        return text

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> FindingKind:
        """Check that ``kind`` is a member or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            FindingKind: The member.

        Raises:
            SEBugReportInvalidKind: If the value is no member.
        """
        member = cls._member(value, FindingKind)
        if member is None:
            allowed = ", ".join(item.value for item in FindingKind)
            raise SEBugReportInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("severity", mode="before")
    def validate_severity(cls, value: JsonValue) -> Optional[Severity]:
        """Check that ``severity`` is a member or its value, and read ``None`` as no value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Severity]: The member, or ``None``.

        Raises:
            SEBugReportInvalidSeverity: If the value is no member.
        """
        if value is None:
            return None
        member = cls._member(value, Severity)
        if member is None:
            allowed = ", ".join(item.value for item in Severity)
            raise SEBugReportInvalidSeverity(f"Invalid severity: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("impact", mode="before")
    def validate_impact(cls, value: JsonValue) -> Optional[Impact]:
        """Check that ``impact`` is a member or its value, and read ``None`` as no value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Impact]: The member, or ``None``.

        Raises:
            SEBugReportInvalidImpact: If the value is no member.
        """
        if value is None:
            return None
        member = cls._member(value, Impact)
        if member is None:
            allowed = ", ".join(item.value for item in Impact)
            raise SEBugReportInvalidImpact(f"Invalid impact: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("persona", mode="before")
    def validate_persona(cls, value: JsonValue) -> str:
        """Check that ``persona`` is a slug or ``*`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped persona.

        Raises:
            SEBugReportInvalidPersona: If the value is neither.
        """
        text = cls._text(value)
        if text == cls.EVERY_PERSONA:
            return text
        slug = cls._matching(value, cls.SLUG_PATTERN)
        if slug is None:
            raise SEBugReportInvalidPersona(
                f"Invalid persona: {value!r}.", f"Must be a lower-case kebab-case slug or {cls.EVERY_PERSONA!r}."
            )
        return slug

    @field_validator("spec_refs", mode="before")
    def validate_spec_refs(cls, value: JsonValue) -> List[str]:
        """Check that ``spec_refs`` is a list of specification IDs, and read ``None`` as an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The IDs.

        Raises:
            SEBugReportInvalidSpecRefs: If the value is no list of IDs.
        """
        if value is None:
            return []
        spec_ids = cls._spec_ids(value, 0)
        if spec_ids is None:
            raise SEBugReportInvalidSpecRefs(
                f"Invalid spec-refs: {value!r}.", "Must be a list of specification IDs without duplicate."
            )
        return spec_ids

    @field_validator("quote", mode="before")
    def validate_quote(cls, value: JsonValue) -> Optional[str]:
        """Check that ``quote`` is a non-empty string of at most ``QUOTE_WORDS_MAX`` words.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped quotation, or ``None``.

        Raises:
            SEBugReportInvalidQuote: If the value is empty, no string or too long.
        """
        if value is None:
            return None
        text = cls._text(value)
        if text is None or len(text.split()) > cls.QUOTE_WORDS_MAX:
            raise SEBugReportInvalidQuote(
                f"Invalid quote: {value!r}.", f"Must be a non-empty string of at most {cls.QUOTE_WORDS_MAX} words."
            )
        return text

    @field_validator("expected", mode="before")
    def validate_expected(cls, value: JsonValue) -> str:
        """Check that ``expected`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEBugReportInvalidExpected: If the value is no string or is empty.
        """
        text = cls._text(value)
        if text is None:
            raise SEBugReportInvalidExpected(f"Invalid expected: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("actual", mode="before")
    def validate_actual(cls, value: JsonValue) -> str:
        """Check that ``actual`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEBugReportInvalidActual: If the value is no string or is empty.
        """
        text = cls._text(value)
        if text is None:
            raise SEBugReportInvalidActual(f"Invalid actual: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("steps", mode="before")
    def validate_steps(cls, value: JsonValue) -> List[str]:
        """Check that ``steps`` is a list of at least one non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped texts.

        Raises:
            SEBugReportInvalidSteps: If the value is no such list.
        """
        texts = cls._texts(value, 1)
        if texts is None:
            raise SEBugReportInvalidSteps(
                f"Invalid steps: {value!r}.", "Must be a list of at least one non-empty string."
            )
        return texts

    @field_validator("script", mode="before")
    def validate_script(cls, value: JsonValue) -> Optional[str]:
        """Check that ``script`` is a relative path with ``/``, and read ``None`` as no value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped path, or ``None``.

        Raises:
            SEBugReportInvalidScript: If the value is no such path.
        """
        if value is None:
            return None
        path = cls._path(value)
        if path is None or cls.PATH_SEPARATOR not in path:
            raise SEBugReportInvalidScript(
                f"Invalid script: {value!r}.", "Must be a relative path with forward slashes."
            )
        return path

    @field_validator("scenario", mode="before")
    def validate_scenario(cls, value: JsonValue) -> str:
        """Check that ``scenario`` has its form and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEBugReportInvalidScenario: If the value is no string or has not its form.
        """
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SEBugReportInvalidScenario(f"Invalid scenario: {value!r}.", "Must be a name without any white space.")
        return text

    @field_validator("rule_refs", mode="before")
    def validate_rule_refs(cls, value: JsonValue) -> List[str]:
        """Check that ``rule_refs`` is a list of at least one non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped texts.

        Raises:
            SEBugReportInvalidRuleRefs: If the value is no such list.
        """
        texts = cls._texts(value, 1)
        if texts is None:
            raise SEBugReportInvalidRuleRefs(
                f"Invalid rule-refs: {value!r}.", "Must be a list of at least one non-empty string."
            )
        return texts

    @field_validator("evidence", mode="before")
    def validate_evidence(cls, value: JsonValue) -> List[str]:
        """Check that ``evidence`` is a list of links, empty or not.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped links.

        Raises:
            SEBugReportInvalidEvidence: If the value is no list or one item is no link.
        """
        if not isinstance(value, (list, tuple)):
            raise SEBugReportInvalidEvidence(f"Invalid evidence: {value!r}.", "Must be a list of links.")
        links: List[str] = []
        for item in value:
            link = cls._link(item)
            if link is None or cls.PATH_SEPARATOR not in link:
                raise SEBugReportInvalidEvidence(
                    f"Invalid evidence: {item!r}.",
                    "Must be a relative path with forward slashes or an HTTP or HTTPS address.",
                )
            links.append(link)
        return links

    @field_validator("intermittent", mode="before")
    def validate_intermittent(cls, value: JsonValue) -> bool:
        """Check that ``intermittent`` is a bool, and read ``None`` as false.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEBugReportInvalidIntermittent: If the value is no bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEBugReportInvalidIntermittent(f"Invalid intermittent: {value!r}.", "Must be true or false.")
        return value

    @field_validator("occurrences", mode="before")
    def validate_occurrences(cls, value: JsonValue) -> List[BugOccurrence]:
        """Check that ``occurrences`` is a list of at least one valid occurrence.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[BugOccurrence]: The occurrences.

        Raises:
            SEBugReportInvalidOccurrences: If the value is no such list or one occurrence is invalid.
        """
        if not isinstance(value, (list, tuple)) or not value:
            raise SEBugReportInvalidOccurrences(
                f"Invalid occurrences: {value!r}.", "Must be a list of at least one occurrence."
            )
        occurrences: List[BugOccurrence] = []
        for item in value:
            try:
                occurrences.append(item if isinstance(item, BugOccurrence) else BugOccurrence.model_validate(item))
            except (SEInvalidBugOccurrenceException, ValidationError) as error:
                raise SEBugReportInvalidOccurrences(
                    "Invalid occurrences: one occurrence is invalid.", "Must hold a run, a build and a date."
                ) from error
        return occurrences

    @field_validator("remote", mode="before")
    def validate_remote(cls, value: JsonValue) -> Optional[str]:
        """Check that ``remote`` is a non-empty string, and read ``None`` as no value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEBugReportInvalidRemote: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = cls._text(value)
        if text is None:
            raise SEBugReportInvalidRemote(f"Invalid remote: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("replay", mode="before")
    def validate_replay(cls, value: JsonValue) -> str:
        """Check that ``replay`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEBugReportInvalidReplay: If the value is no string or is empty.
        """
        text = cls._text(value)
        if text is None:
            raise SEBugReportInvalidReplay(f"Invalid replay: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> BugState:
        """Check that ``state`` is a member or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            BugState: The member.

        Raises:
            SEBugReportInvalidState: If the value is no member.
        """
        member = cls._member(value, BugState)
        if member is None:
            allowed = ", ".join(item.value for item in BugState)
            raise SEBugReportInvalidState(f"Invalid state: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("replays", mode="before")
    def validate_replays(cls, value: JsonValue) -> List[BugReplay]:
        """Check that ``replays`` is a list of valid replays, and read ``None`` as an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[BugReplay]: The replays.

        Raises:
            SEBugReportInvalidReplays: If the value is no list or one replay is invalid.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEBugReportInvalidReplays(f"Invalid replays: {value!r}.", "Must be a list of replays.")
        replays: List[BugReplay] = []
        for item in value:
            try:
                replays.append(item if isinstance(item, BugReplay) else BugReplay.model_validate(item))
            except (SEInvalidBugReplayException, ValidationError) as error:
                raise SEBugReportInvalidReplays(
                    "Invalid replays: one replay is invalid.", "Must hold a date, a build and an outcome."
                ) from error
        return replays

    @model_validator(mode="after")
    def validate_rules(self, info: ValidationInfo) -> BugReport:  # noqa: N804
        """Check the rules of each kind of finding, the fingerprint, the replay command and the cited IDs.

        Args:
            info (ValidationInfo): The validation info, whose context may list the known specification IDs.

        Returns:
            BugReport: The report itself.

        Raises:
            SEBugReportNoSeverity: If a bug has no severity.
            SEBugReportNoSpecRefs: If a bug cites no specification.
            SEBugReportNoQuote: If a bug has no quotation.
            SEBugReportNoScript: If a bug has no script.
            SEBugReportNoImpact: If a usability issue has no impact.
            SEBugReportFingerprintMismatch: If the prefix of the fingerprint is not the one of the kind.
            SEBugReportReplayMismatch: If the replay command does not contain the fingerprint.
            SEBugReportUnknownSpecRef: If a bug cites an ID that the context does not know.
        """
        if self.kind is FindingKind.BUG:
            if self.severity is None:
                raise SEBugReportNoSeverity("Invalid severity: a bug has none.", "Give the bug a severity.")
            if not self.spec_refs:
                raise SEBugReportNoSpecRefs(
                    "Invalid spec-refs: a bug has none.", "Cite the specification it contradicts."
                )
            if self.quote is None:
                raise SEBugReportNoQuote("Invalid quote: a bug has none.", "Quote the line of the specification.")
            if self.script is None:
                raise SEBugReportNoScript("Invalid script: a bug has none.", "Give the script that reproduces it.")
        if self.kind is FindingKind.USABILITY_ISSUE and self.impact is None:
            raise SEBugReportNoImpact("Invalid impact: a usability issue has none.", "Give the issue an impact.")
        prefix = self.fingerprint.split("-", 1)[0]
        if prefix not in self.PREFIXES[self.kind]:
            raise SEBugReportFingerprintMismatch(
                f"Invalid fingerprint: {self.fingerprint!r}.",
                f"Its prefix must be one of {', '.join(self.PREFIXES[self.kind])} for a {self.kind.value}.",
            )
        if self.fingerprint not in self.replay:
            raise SEBugReportReplayMismatch(
                f"Invalid replay: {self.replay!r}.", f"Must contain the fingerprint {self.fingerprint!r}."
            )
        if self.kind is FindingKind.BUG:
            unknown = self._unknown_ids(self.spec_refs, info)
            if unknown:
                raise SEBugReportUnknownSpecRef(
                    f"Invalid spec-refs: {', '.join(unknown)}.", "Cite IDs of pages that exist in the specifications."
                )
        return self
