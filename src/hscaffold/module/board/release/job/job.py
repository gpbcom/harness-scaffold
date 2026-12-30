from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, List, Mapping, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.config import ReleaseConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.module.board.release.artefact.record.enums import ArtefactState, PublicationDecision
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.module.board.release.build.factory.factory import ArtefactBuildFactory
from hscaffold.module.board.release.publish.index.index import ArtefactIndex
from hscaffold.module.board.release.publish.run.factory.factory import ArtefactPublishRunFactory
from hscaffold.module.setup.generation.pack.set import PackSet


class ReleaseHostJob:
    """What a ``--local`` run does in the host's release job after the tag (UC-F6-11, FL-F6-03, BR-F6-11).

    Attributes:
        ARTEFACT_VARIABLE (ClassVar[str]): The variable that names the artefact to publish.
        VERSION_PLACEHOLDER (ClassVar[str]): What stands for the version in the artefacts folder.
        ATTACHED_LINE (ClassVar[str]): The line printed for an attached file.
        PUBLISHED_LINE (ClassVar[str]): The line printed for a published file.
        SKIPPED_LINE (ClassVar[str]): The line printed for a file that was already published.
        root (Path): The root of the project.
        config (HarnessConfig): The validated ``harness.yaml``.
        adapter (GitHostAdapter): The Git host.
        console (TerminalConsole): The console the lines are printed on.
        environment (Mapping[str, str]): The variables of the job, the secrets among them.
        packs (Optional[PackSet]): The language packs, ``None`` for a new set.
        index (Optional[ArtefactIndex]): Where the published files are looked up, ``None`` for the default.
        logger (Logger): Logger instance.

    Notes:
        - **No secret is ever logged or printed.**
        - Every step can run again and does nothing twice.
    """

    ARTEFACT_VARIABLE: ClassVar[str] = "HSCAFFOLD_RELEASE_ARTEFACT"
    VERSION_PLACEHOLDER: ClassVar[str] = "<version>"
    ATTACHED_LINE: ClassVar[str] = "Attached {file} to {tag}."
    PUBLISHED_LINE: ClassVar[str] = "Published {file} to {target}."
    SKIPPED_LINE: ClassVar[str] = "Already published: {file} to {target}."

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        adapter: GitHostAdapter,
        console: TerminalConsole,
        environment: Mapping[str, str],
        packs: Optional[PackSet] = None,
        index: Optional[ArtefactIndex] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the job.

        Args:
            root (Path): The root of the project.
            config (HarnessConfig): The validated ``harness.yaml``.
            adapter (GitHostAdapter): The Git host.
            console (TerminalConsole): The console the lines are printed on.
            environment (Mapping[str, str]): The variables of the job.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            index (Optional[ArtefactIndex]): The index, the publication's default when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.config = config
        self.adapter = adapter
        self.console = console
        self.environment = environment
        self.packs = packs
        self.index = index
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _warn(self, degradation: Degradation) -> None:
        """Print what the host could not do, and what the person does instead.

        Args:
            degradation (Degradation): The degradation of the host.
        """
        self.logger.warning("The host degraded %s: %s", degradation.operation, degradation.reason)
        self.console.line(LineKind.WARNING, f"{degradation.reason} {degradation.instead}")

    ############################
    # Publicly Exposed Methods #
    ############################

    def out_dir(self, version: str) -> Path:
        """Give the folder the artefacts of a version are gathered in.

        Args:
            version (str): The version of the release.

        Returns:
            Path: The folder under the root.
        """
        release = self.config.release if self.config.release else ReleaseConfig()
        folder = release.artefacts_dir.replace(self.VERSION_PLACEHOLDER, version)
        self.logger.debug("The artefacts of %s are gathered in %s.", version, folder)
        return self.root / folder

    def artefact(self) -> Optional[str]:
        """Give the name of the artefact to publish.

        Returns:
            Optional[str]: The stripped value of ``ARTEFACT_VARIABLE``, ``None`` when it is unset or empty.
        """
        name = self.environment.get(self.ARTEFACT_VARIABLE, "").strip()
        self.logger.debug("The artefact to publish is %r.", name)
        return name if name else None

    async def gather(self, version: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]:
        """Gather the files that the steps of the workflow built.

        Args:
            version (str): The version of the release.
            names (Optional[Sequence[str]]): The artefacts to gather, every one when ``None``.

        Returns:
            List[ReleaseArtefactRecord]: The records of the files, none without artefacts.

        Raises:
            SEArtefactPackMissingError: If no pack builds a package artefact of a selected name.
            SEArtefactFileMissingError: If an artefact gives no file.
            SEArtefactVersionMismatchError: If a package file gives another version than the release's.
            SEReleaseBuildFailed: If two files have the same name.
        """
        build = ArtefactBuildFactory(
            self.root, self.config, version, self.out_dir(version), names, run_steps=False, packs=self.packs
        ).create()
        await build.execute()
        self.logger.info("Gathered %d files of %s.", len(build.records), version)
        return build.records

    async def attach(self, version: str, notes: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]:
        """Create the host's release with the files attached, and check which ones it holds.

        Args:
            version (str): The version of the release.
            notes (str): The release notes.
            names (Optional[Sequence[str]]): The artefacts to attach, every one when ``None``.

        Returns:
            List[ReleaseArtefactRecord]: The records, ``ATTACHED`` when the release lists the file, else ``FAILED``.

        Raises:
            SEArtefactPackMissingError: If no pack builds a package artefact of a selected name.
            SEArtefactFileMissingError: If an artefact gives no file.
            SEArtefactVersionMismatchError: If a package file gives another version than the release's.
            SEReleaseBuildFailed: If two files have the same name.
        """
        records = await self.gather(version, names)
        tag = f"v{version}"
        folder = self.out_dir(version)
        assets = [folder / record.file for record in records]
        degradation = await asyncio.to_thread(self.adapter.create_release, tag, notes, assets)
        if degradation is not None:
            self._warn(degradation)
        listed = await asyncio.to_thread(self.adapter.release_assets, tag)
        if isinstance(listed, Degradation):
            self._warn(listed)
            listed = []
        marked: List[ReleaseArtefactRecord] = []
        for record in records:
            held = PurePosixPath(record.file).name in listed
            state = ArtefactState.ATTACHED if held else ArtefactState.FAILED
            marked.append(record.model_copy(update={"state": state}))
            if held:
                self.console.line(LineKind.DONE, self.ATTACHED_LINE.format(file=record.file, tag=tag))
            else:
                self.logger.warning("The release %s does not list the file %s.", tag, record.file)
        self.logger.info("Checked %d files of the release %s.", len(marked), tag)
        return marked

    async def publish(self, version: str, name: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]:
        """Publish one artefact with its secret, unless it is already published.

        Args:
            version (str): The version of the release.
            name (str): The name of the artefact to publish.
            names (Optional[Sequence[str]]): The artefacts to gather, every one when ``None``.

        Returns:
            List[ReleaseArtefactRecord]: The published records of the artefact.

        Raises:
            SEReleasePublicationRefused: If a file is published with another checksum.
            SEReleasePublicationFailed: If the publish step fails.
            SEReleaseSecretMissing: If the secret of the artefact is missing.
        """
        records = await self.gather(version, names)
        run = ArtefactPublishRunFactory(
            self.root,
            self.config,
            version,
            self.out_dir(version),
            records,
            name,
            self.index,
            self.environment,
            self.packs,
        ).create()
        await run.execute()
        skipped = run.decision is PublicationDecision.SKIP
        kind = LineKind.SKIPPED if skipped else LineKind.DONE
        line = self.SKIPPED_LINE if skipped else self.PUBLISHED_LINE
        for record in run.published:
            self.console.line(kind, line.format(file=record.file, target=record.publish_to))
        self.logger.info("Handled the publication of %d files of %s.", len(run.published), name)
        return run.published
