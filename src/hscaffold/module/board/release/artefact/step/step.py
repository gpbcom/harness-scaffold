from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.artefact.config import ReleaseArtefactConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.release.artefact.artefact import ReleaseArtefact
from hscaffold.module.board.release.artefact.exception import SEArtefactPackMissingError
from hscaffold.module.board.release.version.version import ReleaseVersions


class ArtefactSteps:
    """The neutral steps that write a release's version and build its artefacts (REQ-T02-07).

    Attributes:
        DOCKER_BUILD (ClassVar[Tuple[str, ...]]): The command that builds an image.
        DEFAULT_DOCKERFILE (ClassVar[str]): The Dockerfile of an image that names none.
        DEFAULT_CONTEXT (ClassVar[str]): The build context of an image that names none.
        BUILD_PREFIX (ClassVar[str]): The prefix of the name of a build step.
        logger (Logger): The logger of the steps.

    Notes:
        - **Nothing is run here**: the release flow and the Git host adapters render the steps.
        - An archive has no step, since the engine makes it itself.
    """

    DOCKER_BUILD: ClassVar[Tuple[str, ...]] = ("docker", "buildx", "build")
    DEFAULT_DOCKERFILE: ClassVar[str] = "Dockerfile"
    DEFAULT_CONTEXT: ClassVar[str] = "."
    BUILD_PREFIX: ClassVar[str] = "build-"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the steps helper.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _package_artefact(
        self, config: HarnessConfig, entry: ReleaseArtefactConfig, packs: Sequence[LanguagePack]
    ) -> ReleaseArtefact:
        """Find the artefact a language pack builds for a package entry.

        Args:
            config (HarnessConfig): The configuration of the harness.
            entry (ReleaseArtefactConfig): The package entry.
            packs (Sequence[LanguagePack]): The language packs of the release.

        Returns:
            ReleaseArtefact: The artefact of the pack with the name of the entry.

        Raises:
            SEArtefactPackMissingError: If the pack is not given, or returns no artefact of the name.
        """
        pack = next((pack for pack in packs if pack.describe().id == entry.pack), None)
        if pack is None:
            self.logger.error("The pack %s of the artefact %s is not given.", entry.pack, entry.name)
            raise SEArtefactPackMissingError(
                f"The language pack {entry.pack} of the artefact {entry.name} is missing.",
                f"Add {entry.pack} to the languages of harness.yaml.",
            )
        artefact = next((found for found in pack.release_artefacts(config) if found.name == entry.name), None)
        if artefact is None:
            self.logger.error("The pack %s builds no artefact named %s.", entry.pack, entry.name)
            raise SEArtefactPackMissingError(
                f"The language pack {entry.pack} builds no artefact named {entry.name}.",
                "Name an artefact the pack builds, or remove it from release.artefacts.",
            )
        return artefact

    def _build_step(
        self, config: HarnessConfig, entry: ReleaseArtefactConfig, version: str, packs: Sequence[LanguagePack]
    ) -> Optional[CiStep]:
        """Render the build step of one artefact.

        Args:
            config (HarnessConfig): The configuration of the harness.
            entry (ReleaseArtefactConfig): The artefact.
            version (str): The version of the release.
            packs (Sequence[LanguagePack]): The language packs of the release.

        Returns:
            Optional[CiStep]: The step, ``None`` for an archive.

        Raises:
            SEArtefactPackMissingError: If the pack of a package is not given, or returns no artefact of its name.
        """
        name = self.BUILD_PREFIX + entry.name
        self.logger.debug("Rendering the %s artefact %s.", entry.kind.value, entry.name)
        match entry.kind:
            case ArtefactKind.PACKAGE:
                artefact = self._package_artefact(config, entry, packs)
                return CiStep(name=name, arguments=artefact.build, working_folder=artefact.working_folder)
            case ArtefactKind.IMAGE:
                arguments = [
                    *self.DOCKER_BUILD,
                    "--file",
                    entry.dockerfile or self.DEFAULT_DOCKERFILE,
                    "--tag",
                    f"{entry.image}:{version}",
                    entry.context or self.DEFAULT_CONTEXT,
                ]
                return CiStep(name=name, arguments=arguments, working_folder=entry.folder)
            case ArtefactKind.BINARY:
                return CiStep(name=name, arguments=entry.command_arguments, working_folder=entry.folder)
            case ArtefactKind.ARCHIVE:
                return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def version_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]:
        """List the steps that write the release's version into the manifests of its packages.

        Args:
            config (HarnessConfig): The configuration of the harness.
            version (str): The version of the release, written ``x.y.z``.
            packs (Sequence[LanguagePack]): The language packs of the release.

        Returns:
            List[CiStep]: The steps, pack by pack in the order given, none without a ``release`` section.

        Raises:
            SEReleaseVersionRefused: If the version is not written ``x.y.z``.
        """
        ReleaseVersions().parse(version)
        if config.release is None:
            self.logger.debug("There is no release section, so no version step.")
            return []
        steps: List[CiStep] = []
        for pack in packs:
            pack_id = pack.describe().id
            folders = list(
                dict.fromkeys(
                    entry.folder
                    for entry in config.release.artefacts
                    if entry.kind is ArtefactKind.PACKAGE and entry.pack == pack_id
                )
            )
            if folders:
                steps.extend(pack.release_version(version, folders))
        self.logger.info("Rendered %d version steps.", len(steps))
        return steps

    def build_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]:
        """List the steps that build the release's artefacts.

        Args:
            config (HarnessConfig): The configuration of the harness.
            version (str): The version of the release, written ``x.y.z``.
            packs (Sequence[LanguagePack]): The language packs of the release.

        Returns:
            List[CiStep]: One step per artefact but an archive, in the order of ``release.artefacts``.

        Raises:
            SEReleaseVersionRefused: If the version is not written ``x.y.z``.
            SEArtefactPackMissingError: If the pack of a package is not given, or returns no artefact of its name.
        """
        ReleaseVersions().parse(version)
        if config.release is None:
            self.logger.debug("There is no release section, so no build step.")
            return []
        rendered = [self._build_step(config, entry, version, packs) for entry in config.release.artefacts]
        steps = [step for step in rendered if step is not None]
        self.logger.info("Rendered %d build steps.", len(steps))
        return steps

    def steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]:
        """List every step of the release's artefacts, the version first.

        Args:
            config (HarnessConfig): The configuration of the harness.
            version (str): The version of the release, written ``x.y.z``.
            packs (Sequence[LanguagePack]): The language packs of the release.

        Returns:
            List[CiStep]: The version steps, then the build steps.

        Raises:
            SEReleaseVersionRefused: If the version is not written ``x.y.z``.
            SEArtefactPackMissingError: If the pack of a package is not given, or returns no artefact of its name.
        """
        steps = self.version_steps(config, version, packs) + self.build_steps(config, version, packs)
        self.logger.info("Rendered %d release steps.", len(steps))
        return steps
