from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.model.module.board.release.change.change import ReleaseChange
from hscaffold.model.module.board.release.enums import ReleaseOutcome, ReleaseState
from hscaffold.model.module.board.release.record.exception import (
    SEReleaseRecordInvalidArtefacts,
    SEReleaseRecordInvalidBranch,
    SEReleaseRecordInvalidCommit,
    SEReleaseRecordInvalidDefinition,
    SEReleaseRecordInvalidPath,
    SEReleaseRecordInvalidSuites,
    SEReleaseRecordInvalidTag,
    SEReleaseRecordInvalidVerdict,
    SEReleaseRecordInvalidVersion,
)
from hscaffold.model.module.board.release.suite.suite import SuiteResult


class ReleaseRecord(BaseModel):
    """The record of one release of a version (E-F6-03, BR-F6-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads kebab-case aliases and field names.
        VERSION_PATTERN (ClassVar[str]): The shape of a version, as ``1.2.3``.
        REQUIRED (ClassVar[Dict[str, str]]): The fields that have no default, with their alias.
        version (str): The version, as ``x.y.z``, with no leading ``v``.
        tag (str): The tag, ``v`` followed by the version.
        branch (str): The release branch, ``release/`` followed by the version.
        from_commit (str): The commit the release starts from.
        last_tag (Optional[str]): The tag of the previous release, if any.
        started_by (Optional[str]): Who started the release, if known.
        suites (List[SuiteResult]): The results of the suites, at least one.
        verdict (ReleaseOutcome): The verdict, passed only when every suite passed.
        changes (List[ReleaseChange]): The changes the release carries.
        notes_path (str): The relative path of the release notes.
        report_path (str): The relative path of the test report.
        raw_reports_dir (str): The relative path of the folder of raw reports.
        pull_requests (List[int]): The numbers of the pull requests the release carries.
        definition (Optional[str]): The version of the release definition the release makes, ``None`` for a release by
            hand.
        artefacts (List[ReleaseArtefactRecord]): The built files of the release, each file once.
        state (ReleaseState): Where the release is in its course.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=False,
    )

    VERSION_PATTERN: ClassVar[str] = r"^\d+\.\d+\.\d+$"
    REQUIRED: ClassVar[Dict[str, str]] = {
        "version": "version",
        "tag": "tag",
        "branch": "branch",
        "from_commit": "from-commit",
        "suites": "suites",
        "verdict": "verdict",
        "notes_path": "notes-path",
        "report_path": "report-path",
        "raw_reports_dir": "raw-reports-dir",
    }

    version: str = Field(description="The version, as x.y.z, with no leading v.")
    tag: str = Field(description="The tag, v followed by the version.")
    branch: str = Field(description="The release branch, release/ followed by the version.")
    from_commit: str = Field(description="The commit the release starts from.")
    last_tag: Optional[str] = Field(default=None, description="The tag of the previous release.")
    started_by: Optional[str] = Field(default=None, description="Who started the release.")
    suites: List[SuiteResult] = Field(description="The results of the suites, at least one.")
    verdict: ReleaseOutcome = Field(description="The verdict, passed only when every suite passed.")
    changes: List[ReleaseChange] = Field(default=[], description="The changes the release carries.")
    notes_path: str = Field(description="The relative path of the release notes.")
    report_path: str = Field(description="The relative path of the test report.")
    raw_reports_dir: str = Field(description="The relative path of the raw reports.")
    pull_requests: List[int] = Field(default=[], description="The numbers of the pull requests the release carries.")
    definition: Optional[str] = Field(default=None, description="The version of the release definition it makes.")
    artefacts: List[ReleaseArtefactRecord] = Field(default=[], description="The built files of the release.")
    state: ReleaseState = Field(default=ReleaseState.REQUESTED, description="Where the release is in its course.")

    @model_validator(mode="before")
    def validate_required(cls, data: JsonValue) -> JsonValue:
        """Give a missing required field the value ``None``, so that its own validator refuses it.

        Args:
            data (JsonValue): The raw input.

        Returns:
            JsonValue: The input, with each missing required field set to ``None``.
        """
        if not isinstance(data, dict):
            return data
        missing = {name: None for name, alias in cls.REQUIRED.items() if name not in data and alias not in data}
        return {**missing, **data}

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that ``version`` is ``x.y.z`` of digits, with no leading ``v``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SEReleaseRecordInvalidVersion: If the value is no string or does not match.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.VERSION_PATTERN, text):
            raise SEReleaseRecordInvalidVersion(
                f"Invalid version: {value!r}.", "Must be three numbers separated by dots, with no leading v."
            )
        return text

    @field_validator("tag", mode="before")
    def validate_tag(cls, value: JsonValue, info: ValidationInfo) -> str:
        """Check that ``tag`` is ``v`` followed by the version.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The fields already validated.

        Returns:
            str: The stripped tag.

        Raises:
            SEReleaseRecordInvalidTag: If the value is no string or is not ``v`` and the version.
        """
        text = value.strip() if isinstance(value, str) else ""
        if text != f"v{info.data.get('version')}":
            raise SEReleaseRecordInvalidTag(f"Invalid tag: {value!r}.", "Must be v followed by the version.")
        return text

    @field_validator("branch", mode="before")
    def validate_branch(cls, value: JsonValue, info: ValidationInfo) -> str:
        """Check that ``branch`` is ``release/`` followed by the version.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The fields already validated.

        Returns:
            str: The stripped branch.

        Raises:
            SEReleaseRecordInvalidBranch: If the value is no string or is not ``release/`` and the version.
        """
        text = value.strip() if isinstance(value, str) else ""
        if text != f"release/{info.data.get('version')}":
            raise SEReleaseRecordInvalidBranch(
                f"Invalid branch: {value!r}.", "Must be release/ followed by the version."
            )
        return text

    @field_validator("from_commit", mode="before")
    def validate_from_commit(cls, value: JsonValue) -> str:
        """Check that ``from_commit`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEReleaseRecordInvalidCommit: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEReleaseRecordInvalidCommit(f"Invalid from_commit: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("suites", mode="before")
    def validate_suites(cls, value: JsonValue) -> List[JsonValue]:
        """Check that ``suites`` is a list of at least one suite.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[JsonValue]: The suites, for Pydantic to build.

        Raises:
            SEReleaseRecordInvalidSuites: If the value is no list, is empty, or holds an item that is no suite.
        """
        if not isinstance(value, (list, tuple)) or not value:
            raise SEReleaseRecordInvalidSuites(f"Invalid suites: {value!r}.", "Must be a list of at least one suite.")
        if not all(isinstance(item, (dict, SuiteResult)) for item in value):
            raise SEReleaseRecordInvalidSuites(f"Invalid suites: {value!r}.", "Every item must be a suite result.")
        return list(value)

    @field_validator("verdict", mode="before")
    def validate_verdict(cls, value: JsonValue) -> ReleaseOutcome:
        """Check that ``verdict`` is a ``ReleaseOutcome`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ReleaseOutcome: The verdict.

        Raises:
            SEReleaseRecordInvalidVerdict: If the value is neither a ``ReleaseOutcome`` nor one of its values.
        """
        if isinstance(value, ReleaseOutcome):
            return value
        if isinstance(value, str) and value in {member.value for member in ReleaseOutcome}:
            return ReleaseOutcome(value)
        raise SEReleaseRecordInvalidVerdict(
            f"Invalid verdict: {value!r}.",
            f"Must be one of: {', '.join(member.value for member in ReleaseOutcome)}.",
        )

    @field_validator("changes", "pull_requests", mode="before")
    def validate_list(cls, value: JsonValue) -> JsonValue:
        """Give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The input, or an empty list for ``None``.
        """
        return [] if value is None else value

    @field_validator("definition", mode="before")
    def validate_definition(cls, value: JsonValue, info: ValidationInfo) -> Optional[str]:
        """Check that ``definition`` is ``None`` or the version of the release.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The fields already validated.

        Returns:
            Optional[str]: The stripped version of the definition, or ``None``.

        Raises:
            SEReleaseRecordInvalidDefinition: If the value is no string, is empty or is not the version.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text or text != info.data.get("version"):
            raise SEReleaseRecordInvalidDefinition(f"Invalid definition: {value!r}.", "Must be the version.")
        return text

    @field_validator("artefacts", mode="before")
    def validate_artefacts(cls, value: JsonValue) -> List[JsonValue]:
        """Check that ``artefacts`` is a list of artefact records, ``None`` giving the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[JsonValue]: The artefacts, for Pydantic to build.

        Raises:
            SEReleaseRecordInvalidArtefacts: If the value is no list or holds an item that is no artefact record.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(item, (dict, ReleaseArtefactRecord)) for item in value
        ):
            raise SEReleaseRecordInvalidArtefacts(
                f"Invalid artefacts: {value!r}.", "Must be a list of artefact records."
            )
        return list(value)

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> JsonValue:
        """Give ``None`` the state ``REQUESTED``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The input, or ``REQUESTED`` for ``None``.
        """
        return ReleaseState.REQUESTED if value is None else value

    @field_validator("notes_path", "report_path", "raw_reports_dir", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that a path is a non-empty relative POSIX path.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEReleaseRecordInvalidPath: If the value is no string, is empty, absolute, or holds a backslash.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or text.startswith("/") or "\\" in text or re.match(r"^[A-Za-z]:", text):
            raise SEReleaseRecordInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty relative POSIX path.")
        return text

    @model_validator(mode="after")
    def validate_verdict_for_suites(self) -> ReleaseRecord:  # noqa: N804
        """Check that a passed verdict goes with suites that all passed (BR-F6-03).

        Returns:
            ReleaseRecord: The model.

        Raises:
            SEReleaseRecordInvalidVerdict: If the verdict is passed while a suite has a failure.
        """
        if self.verdict == ReleaseOutcome.PASSED and any(suite.failed > 0 for suite in self.suites):
            raise SEReleaseRecordInvalidVerdict(
                f"Invalid verdict: {self.verdict.value!r}.",
                "Must be failed when a suite has a failure.",
            )
        return self

    @model_validator(mode="after")
    def validate_artefact_files(self) -> ReleaseRecord:  # noqa: N804
        """Check that no two artefacts name the same file.

        Returns:
            ReleaseRecord: The model.

        Raises:
            SEReleaseRecordInvalidArtefacts: If two artefacts have the same file.
        """
        files = [artefact.file for artefact in self.artefacts]
        if len(set(files)) != len(files):
            raise SEReleaseRecordInvalidArtefacts(f"Invalid artefacts: {files!r}.", "Must name each file once.")
        return self
