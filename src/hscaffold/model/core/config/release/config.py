from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Set

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.release.artefact.config import ReleaseArtefactConfig
from hscaffold.model.core.config.release.exception import (
    SEReleaseConfigInvalidArtefacts,
    SEReleaseConfigInvalidArtefactsDir,
    SEReleaseConfigInvalidDefinitionsFile,
)


class ReleaseConfig(HarnessSection):
    """The ``release`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``release``.
        DEFINITIONS_FILE_DEFAULT (ClassVar[str]): The page of the roadmap that defines the releases, by default.
        artefacts (List[ReleaseArtefactConfig]): The artefacts a release builds, each name once.
        artefacts_dir (str): The relative POSIX folder the artefacts are written to, ``artefacts`` by default.
        definitions_file (str): The relative POSIX path of the Markdown page that defines the releases.
    """

    SECTION: ClassVar[str] = "release"
    DEFINITIONS_FILE_DEFAULT: ClassVar[str] = "docs/specs/00-vision/roadmap/releases.md"

    artefacts: List[ReleaseArtefactConfig] = Field(
        default_factory=list, description="The artefacts a release builds, each name once."
    )
    artefacts_dir: str = Field(default="artefacts", description="The folder the artefacts are written to.")
    definitions_file: str = Field(
        default=DEFINITIONS_FILE_DEFAULT, description="The Markdown page that defines the releases."
    )

    @field_validator("artefacts", mode="before")
    def validate_artefacts(cls, value: JsonValue) -> JsonValue:
        """Check that the artefacts are a list.

        Args:
            value (JsonValue): The raw artefacts, or ``None``.

        Returns:
            JsonValue: An empty list for ``None``, else the list.

        Raises:
            SEReleaseConfigInvalidArtefacts: If the value is neither ``None`` nor a list.
        """
        if value is None:
            return []
        if isinstance(value, list):
            return value
        raise SEReleaseConfigInvalidArtefacts(
            f"Invalid release.artefacts: a {type(value).__name__}.", "Give a list of artefacts."
        )

    @field_validator("artefacts_dir", mode="before")
    def validate_artefacts_dir(cls, value: JsonValue) -> str:
        """Check that the artefacts folder is a relative POSIX folder inside the project.

        Args:
            value (JsonValue): The raw folder, or ``None``.

        Returns:
            str: ``artefacts`` for ``None``, else the stripped folder.

        Raises:
            SEReleaseConfigInvalidArtefactsDir: If the value is not such a folder.
        """
        if value is None:
            return "artefacts"
        if isinstance(value, str) and re.fullmatch(ReleaseArtefactConfig.PATH_PATTERN, value.strip()):
            return value.strip()
        raise SEReleaseConfigInvalidArtefactsDir(
            f"Invalid release.artefacts-dir: {value!r}.",
            "Give a relative folder with forward slashes, inside the project.",
        )

    @field_validator("definitions_file", mode="before")
    def validate_definitions_file(cls, value: JsonValue) -> str:
        """Check that the definitions file is a relative POSIX Markdown file inside the project.

        Args:
            value (JsonValue): The raw path, or ``None``.

        Returns:
            str: ``DEFINITIONS_FILE_DEFAULT`` for ``None``, else the stripped path.

        Raises:
            SEReleaseConfigInvalidDefinitionsFile: If the value is not such a path.
        """
        if value is None:
            return cls.DEFINITIONS_FILE_DEFAULT
        if isinstance(value, str):
            path = value.strip()
            if path.endswith(".md") and re.fullmatch(ReleaseArtefactConfig.PATH_PATTERN, path):
                return path
        raise SEReleaseConfigInvalidDefinitionsFile(
            f"Invalid release.definitions-file: {value!r}.",
            "Must be a relative .md file with forward slashes, inside the project.",
        )

    @model_validator(mode="after")
    def validate_artefact_names(self) -> ReleaseConfig:  # noqa: N804
        """Check that no two artefacts share a name.

        Returns:
            ReleaseConfig: The model.

        Raises:
            SEReleaseConfigInvalidArtefacts: If a name is used twice.
        """
        seen: Set[str] = set()
        for artefact in self.artefacts:
            if artefact.name in seen:
                raise SEReleaseConfigInvalidArtefacts(
                    f"Invalid release.artefacts: the name {artefact.name!r} is used twice.",
                    "Give each artefact its own name.",
                )
            seen.add(artefact.name)
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def artefact_names(self) -> List[str]:
        """Give the names of the artefacts.

        Returns:
            List[str]: The names, in file order, none without an artefact.
        """
        return [artefact.name for artefact in self.artefacts]
