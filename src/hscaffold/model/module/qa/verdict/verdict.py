from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import Field, JsonValue, ValidationError, field_serializer, field_validator, model_validator

# First-party imports
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.group.exception import SEInvalidCountGroupException
from hscaffold.model.core.entry.group.group import CountGroup
from hscaffold.model.module.qa.enums import PersonaVerdict, ReleaseStatus
from hscaffold.model.module.qa.verdict.coverage.coverage import VerdictCoverage
from hscaffold.model.module.qa.verdict.coverage.exception import SEInvalidVerdictCoverageException
from hscaffold.model.module.qa.verdict.exception import (
    SERunVerdictDegradedPass,
    SERunVerdictInvalidCost,
    SERunVerdictInvalidCoverage,
    SERunVerdictInvalidDegraded,
    SERunVerdictInvalidProvisional,
    SERunVerdictInvalidRunKey,
    SERunVerdictInvalidScriptResults,
    SERunVerdictNoFinding,
    SERunVerdictRunKeyMismatch,
)
from hscaffold.model.module.qa.verdict.model import VerdictModel
from hscaffold.model.module.qa.verdict.result.exception import SEInvalidScriptResultException
from hscaffold.model.module.qa.verdict.result.result import ScriptResult


class RunVerdict(VerdictModel):
    """The verdict of one run of the fleet, written once at its end.

    Attributes:
        RUN_KEY_PATTERN (ClassVar[str]): The pattern of a run key, 12 hexadecimal characters.
        run_key (str): The run key, equal to the key of ``run_id``.
        script_results (List[ScriptResult]): The result of the script of each scenario.
        provisional (List[str]): The personas, among ``persona_verdicts``, that are not approved.
        degraded (bool): True for a run without a test-environment contract.
        coverage (VerdictCoverage): The delivered items an accepted scenario covers.
        cost (Optional[List[CountGroup]]): The tokens by stage, then by model, dumped as a mapping.
    """

    RUN_KEY_PATTERN: ClassVar[str] = r"^[0-9a-f]{12}$"

    run_key: str = Field(description="The run key, the first 12 hexadecimal characters of a SHA-256.")
    script_results: List[ScriptResult] = Field(description="The result of the script of each scenario.")
    provisional: List[str] = Field(default_factory=list, description="The personas that are not approved.")
    degraded: bool = Field(description="True for a run without a test-environment contract.")
    coverage: VerdictCoverage = Field(description="The delivered items an accepted scenario covers.")
    cost: Optional[List[CountGroup]] = Field(default=None, description="The tokens by stage, then by model.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("run_key", mode="before")
    def validate_run_key(cls, value: JsonValue) -> str:
        """Check that ``run-key`` is 12 lower-case hexadecimal characters.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped run key.

        Raises:
            SERunVerdictInvalidRunKey: If the value does not match ``RUN_KEY_PATTERN``.
        """
        text = cls._matching(value, cls.RUN_KEY_PATTERN)
        if text is None:
            raise SERunVerdictInvalidRunKey(
                f"Invalid run-key: {value!r}.", "Must be 12 lower-case hexadecimal characters."
            )
        return text

    @field_validator("script_results", mode="before")
    def validate_script_results(cls, value: JsonValue) -> List[ScriptResult]:
        """Check that ``script-results`` is a list of valid script results.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[ScriptResult]: The results.

        Raises:
            SERunVerdictInvalidScriptResults: If the value is no list, or an item is no valid result.
        """
        results: List[ScriptResult] = []
        if isinstance(value, (list, tuple)):
            for item in value:
                if isinstance(item, ScriptResult):
                    results.append(item)
                    continue
                if not isinstance(item, dict):
                    break
                try:
                    results.append(ScriptResult.model_validate(item))
                except (SEInvalidScriptResultException, ValidationError) as error:
                    raise SERunVerdictInvalidScriptResults(
                        f"Invalid script-results: {value!r}.", "Must be a list of valid script results."
                    ) from error
        if not isinstance(value, (list, tuple)) or len(results) != len(value):
            raise SERunVerdictInvalidScriptResults(
                f"Invalid script-results: {value!r}.", "Must be a list of valid script results."
            )
        return results

    @field_validator("provisional", mode="before")
    def validate_provisional(cls, value: JsonValue) -> List[str]:
        """Check that ``provisional`` is a list of strings, and read ``None`` as an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped persona IDs.

        Raises:
            SERunVerdictInvalidProvisional: If the value is no list of persona IDs.
        """
        if value is None:
            return []
        texts = cls._texts(value, 0)
        if texts is None:
            raise SERunVerdictInvalidProvisional(
                f"Invalid provisional: {value!r}.", "Must be a list of persona IDs of persona-verdicts."
            )
        return texts

    @field_validator("degraded", mode="before")
    def validate_degraded(cls, value: JsonValue) -> bool:
        """Check that ``degraded`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SERunVerdictInvalidDegraded: If the value is not a bool.
        """
        if not isinstance(value, bool):
            raise SERunVerdictInvalidDegraded(f"Invalid degraded: {value!r}.", "Must be true or false.")
        return value

    @field_validator("coverage", mode="before")
    def validate_coverage(cls, value: JsonValue) -> VerdictCoverage:
        """Check that ``coverage`` is a valid coverage.

        Args:
            value (JsonValue): The raw input.

        Returns:
            VerdictCoverage: The coverage.

        Raises:
            SERunVerdictInvalidCoverage: If the value is no mapping or coverage, or is invalid.
        """
        if isinstance(value, VerdictCoverage):
            return value
        if isinstance(value, dict):
            try:
                return VerdictCoverage.model_validate(value)
            except (SEInvalidVerdictCoverageException, ValidationError) as error:
                raise SERunVerdictInvalidCoverage(
                    f"Invalid coverage: {value!r}.", "Must hold covered and delivered, with covered at most delivered."
                ) from error
        raise SERunVerdictInvalidCoverage(
            f"Invalid coverage: {value!r}.", "Must hold covered and delivered, with covered at most delivered."
        )

    @field_validator("cost", mode="before")
    def validate_cost(cls, value: Union[JsonValue, List[CountGroup]]) -> Optional[List[CountGroup]]:
        """Read ``cost`` from stages, models and token counts, and keep ``None``.

        Args:
            value (Union[JsonValue, List[CountGroup]]): A mapping of stage to tokens by model, or a list of groups.

        Returns:
            Optional[List[CountGroup]]: The tokens by stage then by model, or ``None``.

        Raises:
            SERunVerdictInvalidCost: If the value is no such map or list, a count is below 0 or a name is given twice.
        """
        if value is None:
            return None
        refusal = SERunVerdictInvalidCost(
            f"Invalid cost: {value!r}.", "Must map each stage to the tokens of each model, at least 0."
        )
        items: List[Union[JsonValue, CountGroup]] = []
        if isinstance(value, dict):
            if not all(isinstance(models, dict) for models in value.values()):
                raise refusal
            items.extend({"key": stage, "counts": models} for stage, models in value.items())
        elif isinstance(value, list):
            if any(isinstance(item, dict) and item.get("counts") is None for item in value):
                raise refusal
            items.extend(value)
        else:
            raise refusal
        cost: List[CountGroup] = []
        for item in items:
            try:
                group = CountGroup.model_validate(item)
            except (SEInvalidCountGroupException, ValidationError) as error:
                raise refusal from error
            stage = cls._text(group.key)
            tokens: Dict[str, int] = {}
            for entry in group.counts:
                model = cls._text(entry.key)
                if model is None or model in tokens:
                    raise refusal
                tokens[model] = entry.count
            if stage is None:
                raise refusal
            counts = [CountEntry(key=model, count=count) for model, count in tokens.items()]
            cost.append(CountGroup(key=stage, counts=counts))
        if len({group.key for group in cost}) != len(cost):
            raise refusal
        return cost

    @field_serializer("cost")
    def serialize_cost(self, cost: Optional[List[CountGroup]]) -> Optional[Dict[str, Dict[str, int]]]:
        """Write ``cost`` back as the mapping of stage to the tokens of each model, keeping ``None``.

        Args:
            cost (Optional[List[CountGroup]]): The groups of the verdict, if any.

        Returns:
            Optional[Dict[str, Dict[str, int]]]: The tokens by stage then by model, or ``None``.
        """
        if cost is None:
            return None
        return {group.key: {entry.key: entry.count for entry in group.counts} for group in cost}

    @model_validator(mode="after")
    def check_run(self) -> RunVerdict:  # noqa: N804
        """Check the run key, the degraded status and the provisional personas against the rest.

        Returns:
            RunVerdict: This model.

        Raises:
            SERunVerdictRunKeyMismatch: If ``run-key`` is not the key of ``run-id``.
            SERunVerdictDegradedPass: If the run is degraded and its status is ``pass``.
            SERunVerdictInvalidProvisional: If a provisional persona has no verdict.
            SERunVerdictNoFinding: If the status is ``pass-with-findings`` with no finding to show for it.
        """
        found = re.fullmatch(self.RUN_ID_PATTERN, self.run_id)
        if found is None or found.group("key") != self.run_key:
            raise SERunVerdictRunKeyMismatch(f"Invalid run-key: {self.run_key!r}.", "Must be the key of run-id.")
        if self.degraded and self.release_status is ReleaseStatus.PASS:
            raise SERunVerdictDegradedPass("Invalid release-status: 'pass'.", "Must not be pass when degraded is true.")
        judged = {entry.persona_id for entry in self.persona_verdicts}
        unknown = [persona for persona in self.provisional if persona not in judged]
        if unknown:
            raise SERunVerdictInvalidProvisional(
                f"Invalid provisional: {unknown!r}.", "Must be personas of persona-verdicts."
            )
        workaround = any(entry.verdict is PersonaVerdict.USABLE_WITH_WORKAROUNDS for entry in self.persona_verdicts)
        if not self.degraded and self.release_status is ReleaseStatus.PASS_WITH_FINDINGS and not workaround:
            raise SERunVerdictNoFinding(
                "Invalid release-status: 'pass-with-findings'.",
                "Must have a usable-with-workarounds persona when degraded is false.",
            )
        return self
