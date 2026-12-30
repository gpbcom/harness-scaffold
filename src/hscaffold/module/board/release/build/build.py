from __future__ import annotations

# Standard library imports
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.orchestrator.run.command.exception import SEFixedCommandUnstartable
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.artefact.config import ReleaseArtefactConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.module.board.release.artefact.record.enums import ArtefactState
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.module.board.release.artefact.archive.archive import ArtefactArchive
from hscaffold.module.board.release.artefact.checksum.checksum import ArtefactChecksums
from hscaffold.module.board.release.artefact.exception import SEArtefactPackMissingError
from hscaffold.module.board.release.artefact.output.output import ArtefactOutputs
from hscaffold.module.board.release.artefact.step.step import ArtefactSteps
from hscaffold.module.board.release.artefact.version.version import ArtefactVersionCheck
from hscaffold.module.board.release.exception import SEReleaseBuildFailed
from hscaffold.module.setup.generation.pack.set import PackSet


class ArtefactBuild(AsyncRunnable):
    """Build the artefacts of a release and record the SHA-256 of their files (REQ-T02-07, BR-F6-11).

    Attributes:
        SAVE_COMMAND (ClassVar[Sequence[str]]): The command that saves a built image to a file.
        SAVE_PREFIX (ClassVar[str]): The prefix of the name of a step that saves an image.
        root (Path): The root of the project.
        config (HarnessConfig): The validated ``harness.yaml``.
        version (str): The version of the release.
        out_dir (Path): The folder the artefacts' files are gathered in.
        names (Optional[List[str]]): The names of the artefacts to build, ``None`` for every one.
        run_steps (bool): Whether the version and build steps run here, or only the built files are gathered. A built
            image is saved to a file either way.
        packs (PackSet): The language packs of the configuration.
        records (List[ReleaseArtefactRecord]): One record per built file, sorted by file, set by ``run``.
        checksum_file (Optional[Path]): The checksum file once written.
        failed_step (Optional[str]): The name of the step that failed.
        logger (Logger): Logger instance.

    Notes:
        - No output of a step is logged or kept.
        - Processes run only through ``FixedCommandFactory``.
        - **Two files of the same name are refused**, so that no artefact is published under another's record.
        - Without the steps, an image was built on this machine by the workflow's build step, so it is saved here
          too: **an artefact with no file has no checksum and is never published**.
    """

    SAVE_COMMAND: ClassVar[Sequence[str]] = ("docker", "image", "save", "--output")
    SAVE_PREFIX: ClassVar[str] = "save-"

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        version: str,
        out_dir: Path,
        names: Optional[Sequence[str]] = None,
        run_steps: bool = True,
        packs: Optional[PackSet] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the runnable.

        Args:
            root (Path): The root of the project.
            config (HarnessConfig): The validated ``harness.yaml``.
            version (str): The version of the release.
            out_dir (Path): The folder the artefacts' files are gathered in.
            names (Optional[Sequence[str]]): The artefacts to build, every one when ``None``, none when empty.
            run_steps (bool): Whether to run the version and build steps.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.config = config
        self.version = version
        self.out_dir = out_dir
        self.names = None if names is None else list(names)
        self.run_steps = run_steps
        self.packs = packs if packs else PackSet()
        self.records: List[ReleaseArtefactRecord] = []
        self.checksum_file: Optional[Path] = None
        self.failed_step: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _selected(self) -> List[ReleaseArtefactConfig]:
        """List the artefacts the release builds.

        Returns:
            List[ReleaseArtefactConfig]: The selected artefacts, in the order of ``release.artefacts``.
        """
        entries = self.config.release.artefacts if self.config.release else []
        selected = [entry for entry in entries if self.names is None or entry.name in self.names]
        self.logger.debug("Selected %d artefacts.", len(selected))
        return selected

    def _package_files(self, entry: ReleaseArtefactConfig, packs: Sequence[LanguagePack]) -> List[Path]:
        """Copy the built files of a package artefact into the artefacts folder.

        Args:
            entry (ReleaseArtefactConfig): The package artefact.
            packs (Sequence[LanguagePack]): The language packs of the release.

        Returns:
            List[Path]: The copies.

        Raises:
            SEArtefactPackMissingError: If no pack builds an artefact of this name.
            SEArtefactFileMissingError: If a pattern of the artefact matches no file.
        """
        artefact = next(
            (
                found
                for pack in packs
                if pack.describe().id == entry.pack
                for found in pack.release_artefacts(self.config)
                if found.name == entry.name
            ),
            None,
        )
        if artefact is None:
            self.logger.error("The pack %s builds no artefact named %s.", entry.pack, entry.name)
            raise SEArtefactPackMissingError(
                f"The language pack {entry.pack} builds no artefact named {entry.name}.",
                "Name an artefact the pack builds, or remove it from release.artefacts.",
            )
        copies: List[Path] = []
        for source in ArtefactChecksums().find(self.root / artefact.working_folder, artefact.files):
            target = self.out_dir / source.name
            shutil.copyfile(source, target)
            copies.append(target)
        self.logger.info("Gathered %d files of the package %s.", len(copies), entry.name)
        return copies

    async def _step(self, name: str, arguments: List[str], folder: Path) -> None:
        """Run one step.

        Args:
            name (str): The name of the step.
            arguments (List[str]): The program and its arguments.
            folder (Path): The folder the step runs in.

        Raises:
            SEReleaseBuildFailed: If the step cannot start or ends with another code than zero.
        """
        command = FixedCommandFactory(arguments, folder).create()
        try:
            await command.execute()
        except SEFixedCommandUnstartable as error:
            self.failed_step = name
            self.logger.error("The step %s cannot start.", name)
            raise SEReleaseBuildFailed(
                f"The step {name} cannot start.",
                "Install its program, and check its folder.",
            ) from error
        code = command.result.exit_code if command.result is not None else -1
        if code != 0:
            self.failed_step = name
            self.logger.error("The step %s ended with exit code %d.", name, code)
            raise SEReleaseBuildFailed(
                f"The step {name} ended with exit code {code}.",
                "Run the step on this machine, correct it, and start the release again.",
            )
        self.logger.info("Ran the step %s.", name)

    async def _gather(
        self, entry: ReleaseArtefactConfig, packs: Sequence[LanguagePack], checked: List[Path]
    ) -> List[Path]:
        """Gather the files of one artefact into the artefacts folder.

        Args:
            entry (ReleaseArtefactConfig): The artefact.
            packs (Sequence[LanguagePack]): The language packs of the release.
            checked (List[Path]): The files whose version is to be checked, which gets those of a package.

        Returns:
            List[Path]: The files of the artefact, the saved tar file for an image.

        Raises:
            SEReleaseBuildFailed: If an image cannot be saved.
            SEArtefactPackMissingError: If no pack builds a package artefact of this name.
            SEArtefactFileMissingError: If an artefact gives no file.
        """
        self.logger.debug("Gathering the %s artefact %s.", entry.kind.value, entry.name)
        match entry.kind:
            case ArtefactKind.PACKAGE:
                files = self._package_files(entry, packs)
                checked.extend(files)
                return files
            case ArtefactKind.BINARY:
                return ArtefactOutputs().collect(self.root, entry, self.version, self.out_dir)
            case ArtefactKind.ARCHIVE:
                return ArtefactArchive().make(self.root, entry, self.version, self.out_dir)
            case ArtefactKind.IMAGE:
                target = self.out_dir / f"{entry.name}-{self.version}.tar"
                arguments = [*self.SAVE_COMMAND, str(target.resolve()), f"{entry.image}:{self.version}"]
                await self._step(self.SAVE_PREFIX + entry.name, arguments, self.root)
                return [target]

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Create the artefacts folder when an artefact is selected."""
        if not self._selected():
            self.logger.debug("No artefact is selected, so no folder is made.")
            return
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.logger.info("Made the artefacts folder %s.", self.out_dir)

    async def run(self) -> None:
        """Build the selected artefacts, gather their files and record their checksums.

        Raises:
            SEReleaseBuildFailed: If a step fails, or two files have the same name.
            SEArtefactPackMissingError: If no pack builds a package artefact of a selected name.
            SEArtefactFileMissingError: If an artefact gives no file.
            SEArtefactVersionMismatchError: If a package file gives another version than the release's.
        """
        selected = self._selected()
        if not selected or self.config.release is None:
            self.logger.info("No artefact to build.")
            return
        packs = self.packs.packs(self.config)
        if self.run_steps:
            release = self.config.release.model_copy(update={"artefacts": selected})
            config = self.config.model_copy(update={"release": release})
            for step in ArtefactSteps().steps(config, self.version, packs):
                await self._step(step.name, step.arguments, self.root / step.working_folder)
        checked: List[Path] = []
        gathered = [(entry, await self._gather(entry, packs, checked)) for entry in selected]
        files = [file for _, found in gathered for file in found]
        if len(set(files)) != len(files):
            self.logger.error("Two built files of the release have the same name.")
            raise SEReleaseBuildFailed(
                "Two built files of the release have the same name.",
                "Give each artefact files of its own name.",
            )
        ArtefactVersionCheck().check(checked, self.version)
        checksums = ArtefactChecksums()
        recorded = [(entry, checksums.record(entry.name, found, self.out_dir)) for entry, found in gathered]
        self.records = sorted(
            (
                ReleaseArtefactRecord(
                    name=entry.name,
                    kind=entry.kind,
                    file=file.path,
                    sha256=file.sha256,
                    publish_to=entry.publish_to,
                    state=ArtefactState.BUILT,
                )
                for entry, found in recorded
                for file in found
            ),
            key=lambda record: record.file,
        )
        self.checksum_file = checksums.write([file for _, found in recorded for file in found], self.out_dir)
        self.logger.info("Built %d files of %d artefacts.", len(self.records), len(selected))

    async def close(self) -> None:
        """Release nothing: every process ended with its command."""
        self.logger.debug("Closed the build of the artefacts.")
