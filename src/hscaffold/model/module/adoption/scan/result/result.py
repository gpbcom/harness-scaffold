from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.adoption.scan.host.host import HostFinding
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding
from hscaffold.model.module.adoption.scan.result.exception import (
    SEScanResultInvalidAiTools,
    SEScanResultInvalidCiFiles,
    SEScanResultInvalidCodeOwners,
    SEScanResultInvalidDurationS,
    SEScanResultInvalidFrontEnds,
    SEScanResultInvalidGaps,
    SEScanResultInvalidHooks,
    SEScanResultInvalidHost,
    SEScanResultInvalidLanguages,
    SEScanResultInvalidRoot,
    SEScanResultInvalidSpecifications,
)
from hscaffold.model.module.adoption.scan.tool.tool import ToolFinding


class ScanResult(BaseModel):
    """Everything a scan found in one project.

    Attributes:
        DURATION_S_MIN (float): The smallest duration, in seconds.
        root (Path): The absolute folder that was scanned.
        duration_s (float): How long the scan took, in seconds.
        languages (List[LanguageFinding]): The languages found.
        host (Optional[HostFinding]): The Git host, ``None`` when it could not be determined.
        ci_files (List[FileFinding]): The continuous integration files found.
        hooks (List[FileFinding]): The Git hooks found.
        code_owners (List[FileFinding]): The code owners files found.
        ai_tools (List[ToolFinding]): The AI tools found.
        specifications (List[str]): The relative POSIX folders that hold specifications.
        front_ends (List[str]): The relative POSIX folders of front ends, ``.`` allowed.
        gaps (List[ScanGap]): The parts the scan could not read or did not scan.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    DURATION_S_MIN: ClassVar[float] = 0.0

    root: Path = Field(description="The absolute folder that was scanned.")
    duration_s: float = Field(default=0.0, description="How long the scan took, in seconds.")
    languages: List[LanguageFinding] = Field(default=[], description="The languages found.")
    host: Optional[HostFinding] = Field(default=None, description="The Git host, None when it is unknown.")
    ci_files: List[FileFinding] = Field(default=[], description="The continuous integration files found.")
    hooks: List[FileFinding] = Field(default=[], description="The Git hooks found.")
    code_owners: List[FileFinding] = Field(default=[], description="The code owners files found.")
    ai_tools: List[ToolFinding] = Field(default=[], description="The AI tools found.")
    specifications: List[str] = Field(default=[], description="The relative POSIX folders of specifications.")
    front_ends: List[str] = Field(default=[], description="The relative POSIX folders of front ends.")
    gaps: List[ScanGap] = Field(default=[], description="The parts the scan could not read or did not scan.")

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
            SEScanResultInvalidRoot: If the value is not an absolute path.
        """
        path = Path(value.strip()) if isinstance(value, str) and value.strip() else value
        if not isinstance(path, Path) or not path.is_absolute():
            raise SEScanResultInvalidRoot(f"Invalid root: {value!r}.", "Must be an absolute path.")
        return path

    @field_validator("duration_s", mode="before")
    def validate_duration_s(cls, value: JsonValue) -> float:
        """Check that ``duration_s`` is a number of at least ``DURATION_S_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            float: The duration, 0.0 for ``None``.

        Raises:
            SEScanResultInvalidDurationS: If the value is not a number, or is below the minimum.
        """
        if value is None:
            return 0.0
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < cls.DURATION_S_MIN:
            raise SEScanResultInvalidDurationS(
                f"Invalid duration-s: {value!r}.", f"Must be a number of at least {cls.DURATION_S_MIN}."
            )
        return float(value)

    @field_validator("host", mode="before")
    def validate_host(cls, value: JsonValue) -> JsonValue:
        """Keep ``None`` and check that any other ``host`` is a host finding.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The host, which the model then validates.

        Raises:
            SEScanResultInvalidHost: If the value is not a host finding.
        """
        if value is not None and not isinstance(value, (HostFinding, dict)):
            raise SEScanResultInvalidHost("Invalid host.", "Must be a host finding or None.")
        return value

    @field_validator("languages", mode="before")
    def validate_languages(cls, value: JsonValue) -> JsonValue:
        """Keep a list of language findings, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEScanResultInvalidLanguages: If the value is not a list of language findings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (LanguageFinding, dict)) for item in value):
            raise SEScanResultInvalidLanguages("Invalid languages.", "Must be a list of language findings.")
        return list(value)

    @field_validator("ci_files", mode="before")
    def validate_ci_files(cls, value: JsonValue) -> JsonValue:
        """Keep a list of file findings, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEScanResultInvalidCiFiles: If the value is not a list of file findings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (FileFinding, dict)) for item in value):
            raise SEScanResultInvalidCiFiles("Invalid ci-files.", "Must be a list of file findings.")
        return list(value)

    @field_validator("hooks", mode="before")
    def validate_hooks(cls, value: JsonValue) -> JsonValue:
        """Keep a list of file findings, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEScanResultInvalidHooks: If the value is not a list of file findings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (FileFinding, dict)) for item in value):
            raise SEScanResultInvalidHooks("Invalid hooks.", "Must be a list of file findings.")
        return list(value)

    @field_validator("code_owners", mode="before")
    def validate_code_owners(cls, value: JsonValue) -> JsonValue:
        """Keep a list of file findings, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEScanResultInvalidCodeOwners: If the value is not a list of file findings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (FileFinding, dict)) for item in value):
            raise SEScanResultInvalidCodeOwners("Invalid code-owners.", "Must be a list of file findings.")
        return list(value)

    @field_validator("ai_tools", mode="before")
    def validate_ai_tools(cls, value: JsonValue) -> JsonValue:
        """Keep a list of tool findings, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEScanResultInvalidAiTools: If the value is not a list of tool findings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ToolFinding, dict)) for item in value):
            raise SEScanResultInvalidAiTools("Invalid ai-tools.", "Must be a list of tool findings.")
        return list(value)

    @field_validator("gaps", mode="before")
    def validate_gaps(cls, value: JsonValue) -> JsonValue:
        """Keep a list of scan gaps, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEScanResultInvalidGaps: If the value is not a list of scan gaps.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ScanGap, dict)) for item in value):
            raise SEScanResultInvalidGaps("Invalid gaps.", "Must be a list of scan gaps.")
        return list(value)

    @field_validator("specifications", mode="before")
    def validate_specifications(cls, value: JsonValue) -> List[str]:
        """Check that ``specifications`` is a list of relative POSIX folders and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped folders.

        Raises:
            SEScanResultInvalidSpecifications: If the value is not a list of relative folders.
        """
        if value is None:
            return []
        message = "Must be a list of relative folders with / separators and no .. part."
        if not isinstance(value, (list, tuple)):
            raise SEScanResultInvalidSpecifications("Invalid specifications.", message)
        folders: List[str] = []
        for item in value:
            if not isinstance(item, str) or not RelativePath().is_relative(item, allow_root=False):
                raise SEScanResultInvalidSpecifications("Invalid specifications.", message)
            folders.append(item.strip())
        return folders

    @field_validator("front_ends", mode="before")
    def validate_front_ends(cls, value: JsonValue) -> List[str]:
        """Check that ``front_ends`` is a list of relative POSIX folders and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped folders.

        Raises:
            SEScanResultInvalidFrontEnds: If the value is not a list of relative folders.
        """
        if value is None:
            return []
        message = "Must be a list of relative folders with / separators and no .. part."
        if not isinstance(value, (list, tuple)):
            raise SEScanResultInvalidFrontEnds("Invalid front-ends.", message)
        folders: List[str] = []
        for item in value:
            if not isinstance(item, str) or not RelativePath().is_relative(item, allow_root=True):
                raise SEScanResultInvalidFrontEnds("Invalid front-ends.", message)
            folders.append(item.strip())
        return folders

    def is_empty(self) -> bool:
        """Tell whether the scan found nothing.

        Returns:
            bool: True when every list is empty and the host is ``None`` or has no remote.
        """
        lists = (
            self.languages,
            self.ci_files,
            self.hooks,
            self.code_owners,
            self.ai_tools,
            self.specifications,
            self.front_ends,
            self.gaps,
        )
        has_remote = self.host is not None and self.host.remote is not None
        return not any(lists) and not has_remote
