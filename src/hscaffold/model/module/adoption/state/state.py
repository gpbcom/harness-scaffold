from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.core.config.company.reference.exception import SEInvalidCompanyReferenceException
from hscaffold.model.core.config.company.reference.reference import CompanyReference
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.inference.config.config import InferenceConfig
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.model.module.adoption.state.exception import (
    SEAdoptStateInvalidExtends,
    SEAdoptStateInvalidImportFrom,
    SEAdoptStateInvalidInference,
    SEAdoptStateInvalidNotRead,
    SEAdoptStateInvalidRoot,
    SEAdoptStateInvalidRules,
    SEAdoptStateInvalidScan,
)


class AdoptState(BaseModel):
    """What the steps of ``adopt`` share while they run.

    Attributes:
        root (Path): The absolute folder of the project being adopted.
        scan (Optional[ScanResult]): The result of the scan step, ``None`` before it ran.
        rules (List[ExtractedRule]): The rules extracted so far.
        not_read (List[ScanGap]): The sources the extraction steps could not read.
        import_from (Optional[ImportSource]): The kind of project to import, ``None`` unless ``--from`` is given.
        inference (InferenceConfig): The settings of the step that infers the code conventions.
        extends (Optional[str]): The company configuration chosen, as ``<git-url>@<version>``.
    """

    model_config = ConfigDict(
        extra="forbid",
        validate_default=True,
        validate_assignment=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    root: Path = Field(description="The absolute folder of the project being adopted.")
    scan: Optional[ScanResult] = Field(default=None, description="The result of the scan step.")
    rules: List[ExtractedRule] = Field(default=[], description="The rules extracted so far.")
    not_read: List[ScanGap] = Field(default=[], description="The sources the extraction steps could not read.")
    import_from: Optional[ImportSource] = Field(
        default=None, description="The kind of project to import, None unless --from is given."
    )
    inference: InferenceConfig = Field(
        default_factory=InferenceConfig, description="The settings of the inference of the conventions."
    )
    extends: Optional[str] = Field(default=None, description="The company configuration, <git-url>@<version>.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("root", mode="before")
    def validate_root(cls, value: JsonValue) -> Path:
        """Check that ``root`` is an absolute path.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Path: The absolute folder.

        Raises:
            SEAdoptStateInvalidRoot: If the value is not an absolute path.
        """
        path = Path(value.strip()) if isinstance(value, str) and value.strip() else value
        if not isinstance(path, Path) or not path.is_absolute():
            raise SEAdoptStateInvalidRoot(f"Invalid root: {value!r}.", "Must be an absolute path.")
        return path

    @field_validator("scan", mode="before")
    def validate_scan(cls, value: JsonValue) -> JsonValue:
        """Keep ``None`` and check that any other ``scan`` is a scan result.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The scan, which the model then validates.

        Raises:
            SEAdoptStateInvalidScan: If the value is not a scan result.
        """
        if value is not None and not isinstance(value, (ScanResult, dict)):
            raise SEAdoptStateInvalidScan("Invalid scan.", "Must be a scan result or None.")
        return value

    @field_validator("rules", mode="before")
    def validate_rules(cls, value: JsonValue) -> JsonValue:
        """Check that ``rules`` is a list of rules, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEAdoptStateInvalidRules: If the value is not a list of rules.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ExtractedRule, dict)) for item in value):
            raise SEAdoptStateInvalidRules("Invalid rules.", "Must be a list of extracted rules.")
        return list(value)

    @field_validator("not_read", mode="before")
    def validate_not_read(cls, value: JsonValue) -> JsonValue:
        """Check that ``not_read`` is a list of scan gaps, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEAdoptStateInvalidNotRead: If the value is not a list of scan gaps.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ScanGap, dict)) for item in value):
            raise SEAdoptStateInvalidNotRead("Invalid not-read.", "Must be a list of scan gaps.")
        return list(value)

    @field_validator("import_from", mode="before")
    def validate_import_from(cls, value: JsonValue) -> Optional[ImportSource]:
        """Keep ``None`` and check that any other ``import_from`` is an import source or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[ImportSource]: The source, or ``None``.

        Raises:
            SEAdoptStateInvalidImportFrom: If the value is neither ``None`` nor an import source.
        """
        if value is None or isinstance(value, ImportSource):
            return value
        allowed = [source.value for source in ImportSource]
        if isinstance(value, str) and value.strip() in allowed:
            return ImportSource(value.strip())
        raise SEAdoptStateInvalidImportFrom(
            f"Invalid import-from: {value!r}.", f"Must be None or one of {', '.join(allowed)}."
        )

    @field_validator("inference", mode="before")
    def validate_inference(cls, value: JsonValue) -> Union[JsonValue, InferenceConfig]:
        """Check that ``inference`` is an inference config, and default ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Union[JsonValue, InferenceConfig]: The settings, which the model then validates.

        Raises:
            SEAdoptStateInvalidInference: If the value is neither ``None`` nor an inference config.
        """
        if value is None:
            return InferenceConfig()
        if not isinstance(value, (InferenceConfig, dict)):
            raise SEAdoptStateInvalidInference("Invalid inference.", "Must be an inference config or None.")
        return value

    @field_validator("extends", mode="before")
    def validate_extends(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``extends`` is a company reference at an exact version.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the text of the reference.

        Raises:
            SEAdoptStateInvalidExtends: If the value is neither ``None`` nor ``<git-url>@<exact version>``.

        Notes:
            - **A value holding ``@`` is never quoted in the message**, since it may hold a password.
        """
        if value is None:
            return None
        try:
            return CompanyReference.model_validate(value).text
        except (SEInvalidCompanyReferenceException, ValidationError) as error:
            shown = "the value is not quoted" if CompanyReference.SEPARATOR in str(value) else repr(value)
            raise SEAdoptStateInvalidExtends(
                f"Invalid extends: {shown}.", "Must be None or <git-url>@<exact version>."
            ) from error
