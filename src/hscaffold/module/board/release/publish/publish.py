from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.artefact.config import ReleaseArtefactConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.module.board.release.artefact.record.enums import PublicationDecision
from hscaffold.module.board.release.artefact.exception import SEArtefactPackMissingError
from hscaffold.module.board.release.artefact.step.step import ArtefactSteps
from hscaffold.module.board.release.version.version import ReleaseVersions


class ArtefactPublication(ArtefactSteps):
    """The decision on each publication of a release and the neutral steps that publish it (REQ-T02-07, BR-F6-11).

    Attributes:
        IMAGE_PUSH (ClassVar[Tuple[str, ...]]): The command that pushes an image.
        PUBLISH_PREFIX (ClassVar[str]): The prefix of the name of a publish step.
        logger (Logger): The logger of the publication.

    Notes:
        - **Nothing is run here**: the release flow and the Git host adapters render the steps.
        - A binary or an archive has no publish step, since it is only attached to the host's release.
        - A package is found in its pack by the rules of ``ArtefactSteps``.
    """

    IMAGE_PUSH: ClassVar[Tuple[str, ...]] = ("docker", "push")
    PUBLISH_PREFIX: ClassVar[str] = "publish-"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the publication helper.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _publish_step(
        self, config: HarnessConfig, entry: ReleaseArtefactConfig, version: str, packs: Sequence[LanguagePack]
    ) -> Optional[CiStep]:
        """Render the publish step of one published artefact.

        Args:
            config (HarnessConfig): The configuration of the harness.
            entry (ReleaseArtefactConfig): The artefact.
            version (str): The version of the release.
            packs (Sequence[LanguagePack]): The language packs of the release.

        Returns:
            Optional[CiStep]: The step, ``None`` for a binary or an archive.

        Raises:
            SEArtefactPackMissingError: If the pack of a package is not given, returns no artefact of its name, or
                gives that artefact no publish command.
        """
        name = self.PUBLISH_PREFIX + entry.name
        self.logger.debug("Rendering the publication of the %s artefact %s.", entry.kind.value, entry.name)
        match entry.kind:
            case ArtefactKind.PACKAGE:
                artefact = self._package_artefact(config, entry, packs)
                if not artefact.publish:
                    self.logger.error("The pack %s gives no command to publish %s.", entry.pack, entry.name)
                    raise SEArtefactPackMissingError(
                        f"The language pack {entry.pack} has no publish command for the artefact {entry.name}.",
                        "Give the pack a publish command, or remove publish-to from the artefact.",
                    )
                return CiStep(name=name, arguments=artefact.publish, working_folder=artefact.working_folder)
            case ArtefactKind.IMAGE:
                image = f"{entry.registry}/{entry.image}" if entry.registry else entry.image
                return CiStep(
                    name=name, arguments=[*self.IMAGE_PUSH, f"{image}:{version}"], working_folder=entry.folder
                )
            case ArtefactKind.BINARY | ArtefactKind.ARCHIVE:
                return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def decide(self, local_sha256: str, remote_sha256: Optional[str]) -> PublicationDecision:
        """Decide whether a built file is published.

        Args:
            local_sha256 (str): The SHA-256 of the built file.
            remote_sha256 (Optional[str]): The SHA-256 of the file already published, ``None`` when there is none.

        Returns:
            PublicationDecision: ``PUBLISH`` without a published file, ``SKIP`` for the same checksum whatever its
                case, ``REFUSE`` for another one.
        """
        if remote_sha256 is None:
            decision = PublicationDecision.PUBLISH
        elif remote_sha256.lower() == local_sha256.lower():
            decision = PublicationDecision.SKIP
        else:
            decision = PublicationDecision.REFUSE
        self.logger.debug("The publication decision is %s.", decision.value)
        return decision

    def secret_name(self, credential_key: str) -> str:
        """Name the host's secret of a credential key.

        Args:
            credential_key (str): The credential key of an artefact.

        Returns:
            str: The key in upper case, each character other than ``A-Z``, ``0-9`` and ``_`` turned into ``_``.
        """
        return re.sub(r"[^A-Z0-9_]", "_", credential_key.upper())

    def credential_keys(self, config: HarnessConfig) -> List[str]:
        """List the credential keys the publications of a release need.

        Args:
            config (HarnessConfig): The configuration of the harness.

        Returns:
            List[str]: The keys of the published artefacts, each once, in the order of ``release.artefacts``.
        """
        entries = config.release.artefacts if config.release else []
        keys = list(
            dict.fromkeys(entry.credential_key for entry in entries if entry.publish_to and entry.credential_key)
        )
        self.logger.debug("The publications need %d credential keys.", len(keys))
        return keys

    def publish_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]:
        """List the steps that publish the release's artefacts.

        Args:
            config (HarnessConfig): The configuration of the harness.
            version (str): The version of the release, written ``x.y.z``.
            packs (Sequence[LanguagePack]): The language packs of the release.

        Returns:
            List[CiStep]: One step per published package or image, in the order of ``release.artefacts``, none without
                a ``release`` section.

        Raises:
            SEReleaseVersionRefused: If the version is not written ``x.y.z``.
            SEArtefactPackMissingError: If the pack of a published package is not given, returns no artefact of its
                name, or gives that artefact no publish command.
        """
        ReleaseVersions().parse(version)
        if config.release is None:
            self.logger.debug("There is no release section, so no publish step.")
            return []
        rendered = [
            self._publish_step(config, entry, version, packs) for entry in config.release.artefacts if entry.publish_to
        ]
        steps = [step for step in rendered if step is not None]
        self.logger.info("Rendered %d publish steps.", len(steps))
        return steps
