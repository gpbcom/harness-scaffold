from __future__ import annotations

# Standard library imports
import json
import shlex
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.config import ReleaseConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.module.board.release.artefact.step.step import ArtefactSteps
from hscaffold.module.board.release.publish.publish import ArtefactPublication
from hscaffold.module.setup.generation.pack.set import PackSet


class ReleaseJobRender:
    """Render the release job of a Git host for a project that declares artefacts (REQ-T02-07, REQ-T03-06).

    Attributes:
        FOLDER (ClassVar[str]): The folder of the release parts, below the pipeline template's folder.
        JOB_PART (ClassVar[str]): The part of the release job.
        STEP_PART (ClassVar[str]): The part of one neutral step before the tag.
        PUBLISH_PART (ClassVar[str]): The part of one publication.
        SENTINEL_VERSION (ClassVar[str]): The version the neutral steps are built for, then replaced.
        VERSION_VARIABLE (ClassVar[str]): The shell variable that holds the version in the job.
        NO_SECRET (ClassVar[str]): What marks the lines of a publication part that need a secret it does not have.
        packs (PackSet): The language packs of the configuration.
        logger (Logger): Logger instance.

    Notes:
        - A host differs only by its templates: the code has no branch on a host's name.
        - **A line of the publication part that names the secret is left out for an artefact with no
          credential key.**
        - **No content of a file is logged**, only counts.
    """

    FOLDER: ClassVar[str] = "release"
    JOB_PART: ClassVar[str] = "job.yml"
    STEP_PART: ClassVar[str] = "step.yml"
    PUBLISH_PART: ClassVar[str] = "publish.yml"
    SENTINEL_VERSION: ClassVar[str] = "9999.9999.9999"
    VERSION_VARIABLE: ClassVar[str] = "${VERSION}"
    NO_SECRET: ClassVar[str] = "<no-secret>"

    def __init__(self, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None:
        """Create the renderer.

        Args:
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.packs = packs if packs else PackSet()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _quoted(self, value: str) -> str:
        """Write a value as a YAML double-quoted scalar.

        Args:
            value (str): The value.

        Returns:
            str: The value in double quotes, escaped as JSON.
        """
        return json.dumps(value, ensure_ascii=False)

    def _fill(self, path: Path, values: Dict[str, str]) -> str:
        """Fill one part and remove its trailing line feeds.

        Args:
            path (Path): The part.
            values (Dict[str, str]): The value of each placeholder.

        Returns:
            str: The filled part, with no trailing line feed.
        """
        return TemplateRenderer().fill(path, values).rstrip("\n")

    def _steps(self, part: Path, steps: List[CiStep]) -> str:
        """Fill one step part for each neutral step, with the version variable in place of the sentinel.

        Args:
            part (Path): The step part.
            steps (List[CiStep]): The neutral steps.

        Returns:
            str: The filled steps, one after the other.
        """
        filled: List[str] = []
        for step in steps:
            folder = PurePosixPath(step.working_folder).as_posix()
            command = shlex.join(step.arguments)
            script = command if folder == "." else f"(cd {shlex.quote(folder)} && {command})"
            values = {
                "name": self._quoted(step.name),
                "folder": self._quoted(folder),
                "command": self._quoted(command),
                "script": self._quoted(script),
            }
            values = {
                name: value.replace(self.SENTINEL_VERSION, self.VERSION_VARIABLE) for name, value in values.items()
            }
            filled.append(self._fill(part, values))
        self.logger.debug("Filled %d release steps.", len(filled))
        return "\n".join(filled)

    def _publications(self, config: HarnessConfig, release: ReleaseConfig, part: Path) -> str:
        """Fill one publication part for each published artefact.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            release (ReleaseConfig): Its ``release`` section.
            part (Path): The publication part.

        Returns:
            str: The filled publications, in the order of ``release.artefacts``.
        """
        publication = ArtefactPublication()
        entries = {entry.name: entry for entry in release.artefacts}
        filled: List[str] = []
        for step in publication.publish_steps(config, self.SENTINEL_VERSION, self.packs.packs(config)):
            entry = entries[step.name.removeprefix(publication.PUBLISH_PREFIX)]
            secret = publication.secret_name(entry.credential_key) if entry.credential_key else self.NO_SECRET
            values = {"name": self._quoted(step.name), "artefact": entry.name, "secret": secret}
            lines = self._fill(part, values).splitlines()
            filled.append("\n".join(line for line in lines if self.NO_SECRET not in line))
        self.logger.debug("Filled %d publications.", len(filled))
        return "\n".join(filled)

    ############################
    # Publicly Exposed Methods #
    ############################

    def has_artefacts(self, config: HarnessConfig) -> bool:
        """Tell whether the release of the project has an artefact.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            bool: ``True`` when ``release.artefacts`` names at least one.
        """
        return bool(config.release and config.release.artefacts)

    def job(self, config: HarnessConfig, parts: Path, values: Dict[str, str]) -> str:
        """Fill the release job with the steps of the artefacts.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            parts (Path): The folder of the pipeline template's parts.
            values (Dict[str, str]): The placeholders of the release job with no artefact.

        Returns:
            str: The filled job, empty when the host has no release job part.

        Raises:
            SEArtefactPackMissingError: If the pack of a package is not given, returns no artefact of its name, or
                gives a published artefact no publish command.
        """
        folder = parts / self.FOLDER
        part = folder / self.JOB_PART
        release = config.release
        if release is None or not part.is_file():
            self.logger.debug("There is no release job with artefacts.")
            return ""
        packs = self.packs.packs(config)
        steps = ArtefactSteps()
        step_part = folder / self.STEP_PART
        filled = {
            **values,
            "version-steps": self._steps(step_part, steps.version_steps(config, self.SENTINEL_VERSION, packs)),
            "build-steps": self._steps(step_part, steps.build_steps(config, self.SENTINEL_VERSION, packs)),
            "publish-steps": self._publications(config, release, folder / self.PUBLISH_PART),
            "artefacts-dir": release.artefacts_dir.replace("<version>", self.VERSION_VARIABLE),
        }
        self.logger.info("Rendered the release job of %d artefacts.", len(release.artefacts))
        return self._fill(part, filled)
