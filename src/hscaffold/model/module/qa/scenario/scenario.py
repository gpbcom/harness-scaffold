from __future__ import annotations

# Standard library imports
import re
from datetime import datetime
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, ValidationInfo, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.enums import Severity, Surface
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.scenario.ambiguity.ambiguity import ScenarioAmbiguity
from hscaffold.model.module.qa.scenario.enums import ScenarioKind, ScenarioOracle, ScenarioStatus
from hscaffold.model.module.qa.scenario.exception import (
    SEQaScenarioInvalidAmbiguity,
    SEQaScenarioInvalidClock,
    SEQaScenarioInvalidFixtures,
    SEQaScenarioInvalidGiven,
    SEQaScenarioInvalidId,
    SEQaScenarioInvalidKind,
    SEQaScenarioInvalidOracle,
    SEQaScenarioInvalidPersona,
    SEQaScenarioInvalidRelease,
    SEQaScenarioInvalidRuleRefs,
    SEQaScenarioInvalidScript,
    SEQaScenarioInvalidSeverityIfFailed,
    SEQaScenarioInvalidSpecRefs,
    SEQaScenarioInvalidStatus,
    SEQaScenarioInvalidSurface,
    SEQaScenarioInvalidThen,
    SEQaScenarioInvalidTitle,
    SEQaScenarioInvalidWhen,
    SEQaScenarioJudgeOutsideUx,
    SEQaScenarioNoCitation,
    SEQaScenarioNoScript,
    SEQaScenarioUnknownSpecRef,
)


class QaScenario(QaModel):
    """One scenario a persona plays against a release.

    Attributes:
        CITATION_PATTERN (ClassVar[str]): The pattern of the citation that ends a ``then`` line.
        CITATION_SEPARATOR (ClassVar[str]): The separator of the IDs of a citation.
        id (str): The ID of the scenario, without any white space.
        title (str): The title of the scenario.
        kind (ScenarioKind): The kind of the scenario.
        persona (str): The slug of the persona that plays the scenario.
        release (str): The release the scenario is planned for.
        spec_refs (List[str]): The IDs of the specifications the scenario rests on, at least one.
        rule_refs (List[str]): The IDs of the business rules the scenario checks.
        fixtures (List[str]): The fixtures the scenario starts from.
        clock (Optional[datetime]): The moment the product clock is set to, with an offset.
        surface (Surface): The surface of the product the persona uses.
        given (List[str]): The starting situation, one line each.
        when (List[str]): The actions of the persona, one line each.
        then (List[str]): The expected outcomes, each ending with its citation.
        oracle (ScenarioOracle): How the outcome is judged.
        severity_if_failed (Severity): The severity of the bug if the scenario fails.
        ambiguity (Optional[ScenarioAmbiguity]): The question the specifications leave open.
        script (Optional[str]): The relative path of the script that plays the scenario.
        status (ScenarioStatus): The status of the scenario.
    """

    CITATION_PATTERN: ClassVar[str] = r"\(([^()]+)\)\.?$"
    CITATION_SEPARATOR: ClassVar[str] = ","

    id: str = Field(description="The ID of the scenario, without any white space.")
    title: str = Field(description="The title of the scenario.")
    kind: ScenarioKind = Field(description="The kind of the scenario.")
    persona: str = Field(description="The slug of the persona that plays the scenario.")
    release: str = Field(description="The release the scenario is planned for.")
    spec_refs: List[str] = Field(description="The IDs of the specifications the scenario rests on, at least one.")
    rule_refs: List[str] = Field(description="The IDs of the business rules the scenario checks.")
    fixtures: List[str] = Field(description="The fixtures the scenario starts from.")
    clock: Optional[datetime] = Field(
        default=None, description="The moment the product clock is set to, with an offset."
    )
    surface: Surface = Field(description="The surface of the product the persona uses.")
    given: List[str] = Field(description="The starting situation, one line each.")
    when: List[str] = Field(description="The actions of the persona, one line each.")
    then: List[str] = Field(description="The expected outcomes, each ending with its citation.")
    oracle: ScenarioOracle = Field(description="How the outcome is judged.")
    severity_if_failed: Severity = Field(description="The severity of the bug if the scenario fails.")
    ambiguity: Optional[ScenarioAmbiguity] = Field(
        default=None, description="The question the specifications leave open."
    )
    script: Optional[str] = Field(default=None, description="The relative path of the script that plays the scenario.")
    status: ScenarioStatus = Field(description="The status of the scenario.")

    ############################
    # Internal Helpers Methods #
    ############################

    @staticmethod
    def _cited(line: str) -> Optional[List[str]]:
        """Read the IDs of the citation that ends a line.

        Args:
            line (str): The ``then`` line.

        Returns:
            Optional[List[str]]: The cited IDs, or ``None`` when the line ends with no valid citation.
        """
        found = re.search(QaScenario.CITATION_PATTERN, line)
        if found is None:
            return None
        cited = [part.strip() for part in found.group(1).split(QaScenario.CITATION_SEPARATOR)]
        if any(re.fullmatch(QaScenario.SPEC_ID_PATTERN, spec_id) is None for spec_id in cited):
            return None
        return cited

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check ``id`` and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The checked value.

        Raises:
            SEQaScenarioInvalidId: If the value is refused.
        """
        checked = cls._matching(value, cls.NAME_PATTERN)
        if checked is None:
            raise SEQaScenarioInvalidId(
                f"Invalid id: {value!r}.", "Must be a non-empty string without any white space."
            )
        return checked

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check ``title`` and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The checked value.

        Raises:
            SEQaScenarioInvalidTitle: If the value is refused.
        """
        checked = cls._text(value)
        if checked is None:
            raise SEQaScenarioInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string.")
        return checked

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ScenarioKind:
        """Check ``kind`` and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ScenarioKind: The checked value.

        Raises:
            SEQaScenarioInvalidKind: If the value is refused.
        """
        checked = cls._member(value, ScenarioKind)
        if checked is None:
            raise SEQaScenarioInvalidKind(f"Invalid kind: {value!r}.", "Must be one of rule, journey, ux, upgrade.")
        return checked

    @field_validator("persona", mode="before")
    def validate_persona(cls, value: JsonValue) -> str:
        """Check ``persona`` and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The checked value.

        Raises:
            SEQaScenarioInvalidPersona: If the value is refused.
        """
        checked = cls._matching(value, cls.SLUG_PATTERN)
        if checked is None:
            raise SEQaScenarioInvalidPersona(f"Invalid persona: {value!r}.", "Must be a lower-case kebab-case slug.")
        return checked

    @field_validator("release", mode="before")
    def validate_release(cls, value: JsonValue) -> str:
        """Check ``release`` and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The checked value.

        Raises:
            SEQaScenarioInvalidRelease: If the value is refused.
        """
        checked = cls._matching(value, cls.NAME_PATTERN)
        if checked is None:
            raise SEQaScenarioInvalidRelease(
                f"Invalid release: {value!r}.", "Must be a non-empty string without any white space."
            )
        return checked

    @field_validator("spec_refs", mode="before")
    def validate_spec_refs(cls, value: JsonValue, info: ValidationInfo) -> List[str]:
        """Check that ``spec_refs`` is a list of known specification IDs.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The validation info, whose context may list the known IDs.

        Returns:
            List[str]: The IDs.

        Raises:
            SEQaScenarioInvalidSpecRefs: If the value is no list of distinct specification IDs.
            SEQaScenarioUnknownSpecRef: If an ID is absent from the known IDs of the context.
        """
        ids = cls._spec_ids(value)
        if ids is None:
            raise SEQaScenarioInvalidSpecRefs(
                f"Invalid spec-refs: {value!r}.", "Must be a list of at least one specification ID."
            )
        unknown = cls._unknown_ids(ids, info)
        if unknown:
            raise SEQaScenarioUnknownSpecRef(
                f"Unknown spec-refs: {', '.join(unknown)}.", "Must be IDs of the specifications."
            )
        return ids

    @field_validator("rule_refs", mode="before")
    def validate_rule_refs(cls, value: JsonValue) -> List[str]:
        """Check ``rule_refs`` and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The checked value.

        Raises:
            SEQaScenarioInvalidRuleRefs: If the value is refused.
        """
        checked = cls._texts(value)
        if checked is None:
            raise SEQaScenarioInvalidRuleRefs(
                f"Invalid rule-refs: {value!r}.", "Must be a list of at least one non-empty string."
            )
        return checked

    @field_validator("fixtures", mode="before")
    def validate_fixtures(cls, value: JsonValue) -> List[str]:
        """Check ``fixtures`` and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The checked value.

        Raises:
            SEQaScenarioInvalidFixtures: If the value is refused.
        """
        checked = cls._texts(value)
        if checked is None:
            raise SEQaScenarioInvalidFixtures(
                f"Invalid fixtures: {value!r}.", "Must be a list of at least one non-empty string."
            )
        return checked

    @field_validator("clock", mode="before")
    def validate_clock(cls, value: JsonValue) -> Optional[datetime]:
        """Check that ``clock`` is an ISO string or a datetime with an offset.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[datetime]: The moment, or ``None``.

        Raises:
            SEQaScenarioInvalidClock: If the value is no moment or has no offset.
        """
        if value is None:
            return None
        moment: Optional[datetime] = None
        if isinstance(value, datetime):
            moment = value
        elif isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if moment is None or moment.utcoffset() is None:
            raise SEQaScenarioInvalidClock(
                f"Invalid clock: {value!r}.", "Must be an ISO 8601 date and time with an offset."
            )
        return moment

    @field_validator("surface", mode="before")
    def validate_surface(cls, value: JsonValue) -> Surface:
        """Check ``surface`` and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Surface: The checked value.

        Raises:
            SEQaScenarioInvalidSurface: If the value is refused.
        """
        checked = cls._member(value, Surface)
        if checked is None:
            raise SEQaScenarioInvalidSurface(f"Invalid surface: {value!r}.", "Must be one of gui, api, cli.")
        return checked

    @field_validator("given", mode="before")
    def validate_given(cls, value: JsonValue) -> List[str]:
        """Check ``given`` and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The checked value.

        Raises:
            SEQaScenarioInvalidGiven: If the value is refused.
        """
        checked = cls._texts(value)
        if checked is None:
            raise SEQaScenarioInvalidGiven(
                f"Invalid given: {value!r}.", "Must be a list of at least one non-empty string."
            )
        return checked

    @field_validator("when", mode="before")
    def validate_when(cls, value: JsonValue) -> List[str]:
        """Check ``when`` and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The checked value.

        Raises:
            SEQaScenarioInvalidWhen: If the value is refused.
        """
        checked = cls._texts(value)
        if checked is None:
            raise SEQaScenarioInvalidWhen(
                f"Invalid when: {value!r}.", "Must be a list of at least one non-empty string."
            )
        return checked

    @field_validator("then", mode="before")
    def validate_then(cls, value: JsonValue, info: ValidationInfo) -> List[str]:
        """Check that every ``then`` line ends with the citation of known specification IDs.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The validation info, whose context may list the known IDs.

        Returns:
            List[str]: The stripped lines.

        Raises:
            SEQaScenarioInvalidThen: If the value is no list of non-empty strings.
            SEQaScenarioNoCitation: If a line does not end with a citation.
            SEQaScenarioUnknownSpecRef: If a cited ID is absent from the known IDs of the context.
        """
        lines = cls._texts(value)
        if lines is None:
            raise SEQaScenarioInvalidThen(
                f"Invalid then: {value!r}.", "Must be a list of at least one non-empty string."
            )
        for line in lines:
            cited = cls._cited(line)
            if cited is None:
                raise SEQaScenarioNoCitation(
                    f"No citation in then: {line!r}.", "Must end with the IDs of its specifications in brackets."
                )
            unknown = cls._unknown_ids(cited, info)
            if unknown:
                raise SEQaScenarioUnknownSpecRef(
                    f"Unknown then citation: {', '.join(unknown)}.", "Must be IDs of the specifications."
                )
        return lines

    @field_validator("oracle", mode="before")
    def validate_oracle(cls, value: JsonValue) -> ScenarioOracle:
        """Check ``oracle`` and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ScenarioOracle: The checked value.

        Raises:
            SEQaScenarioInvalidOracle: If the value is refused.
        """
        checked = cls._member(value, ScenarioOracle)
        if checked is None:
            raise SEQaScenarioInvalidOracle(
                f"Invalid oracle: {value!r}.", "Must be one of exact, invariant, state, permission, document, judge."
            )
        return checked

    @field_validator("severity_if_failed", mode="before")
    def validate_severity_if_failed(cls, value: JsonValue) -> Severity:
        """Check ``severity_if_failed`` and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Severity: The checked value.

        Raises:
            SEQaScenarioInvalidSeverityIfFailed: If the value is refused.
        """
        checked = cls._member(value, Severity)
        if checked is None:
            raise SEQaScenarioInvalidSeverityIfFailed(
                f"Invalid severity-if-failed: {value!r}.", "Must be one of S1, S2, S3, S4."
            )
        return checked

    @field_validator("ambiguity", mode="before")
    def validate_ambiguity(cls, value: JsonValue) -> JsonValue:
        """Check that ``ambiguity`` is a mapping or a ScenarioAmbiguity and return it unchanged.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The value, which pydantic builds into a ScenarioAmbiguity.

        Raises:
            SEQaScenarioInvalidAmbiguity: If the value is neither a mapping nor a ScenarioAmbiguity.
        """
        if value is None or isinstance(value, (dict, ScenarioAmbiguity)):
            return value
        raise SEQaScenarioInvalidAmbiguity(f"Invalid ambiguity: {value!r}.", "Must be a mapping.")

    @field_validator("script", mode="before")
    def validate_script(cls, value: JsonValue) -> Optional[str]:
        """Check that ``script`` is a relative path with forward slashes.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The path, or ``None``.

        Raises:
            SEQaScenarioInvalidScript: If the value is not a relative path.
        """
        if value is None:
            return None
        path = cls._path(value)
        if path is None:
            raise SEQaScenarioInvalidScript(
                f"Invalid script: {value!r}.", "Must be a relative path with forward slashes."
            )
        return path

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> ScenarioStatus:
        """Check ``status`` and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ScenarioStatus: The checked value.

        Raises:
            SEQaScenarioInvalidStatus: If the value is refused.
        """
        checked = cls._member(value, ScenarioStatus)
        if checked is None:
            raise SEQaScenarioInvalidStatus(
                f"Invalid status: {value!r}.", "Must be one of draft, candidate, accepted, retired."
            )
        return checked

    @model_validator(mode="after")
    def validate_scenario(self) -> QaScenario:  # noqa: N804
        """Check the rules across fields.

        Returns:
            QaScenario: The scenario itself.

        Raises:
            SEQaScenarioJudgeOutsideUx: If the oracle is ``judge`` for a kind other than ``ux``.
            SEQaScenarioNoScript: If the scenario is accepted without a script.
        """
        if self.oracle is ScenarioOracle.JUDGE and self.kind is not ScenarioKind.UX:
            raise SEQaScenarioJudgeOutsideUx(
                f"Invalid oracle: {self.oracle.value!r} for the kind {self.kind.value!r}.",
                "Must be used by a scenario of the kind ux only.",
            )
        if self.status is ScenarioStatus.ACCEPTED and self.script is None:
            raise SEQaScenarioNoScript("Invalid script: None for an accepted scenario.", "Must be a relative path.")
        return self
