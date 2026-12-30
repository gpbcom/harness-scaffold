from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Mapping, Optional, Sequence

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.orchestrator.run.command.exception import SEFixedCommandUnstartable
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.module.board.release.artefact.record.enums import ArtefactState, PublicationDecision
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.module.board.release.exception import (
    SEReleasePublicationFailed,
    SEReleasePublicationRefused,
    SEReleaseSecretMissing,
)
from hscaffold.module.board.release.publish.index.folder.folder import FolderIndex
from hscaffold.module.board.release.publish.index.index import ArtefactIndex
from hscaffold.module.board.release.publish.publish import ArtefactPublication
from hscaffold.module.setup.generation.pack.set import PackSet


class ArtefactPublishRun(AsyncRunnable):
    """Publish one artefact of a release after its tag, never overwriting a published file (REQ-T02-07, BR-F6-11).

    Attributes:
        root (Path): The root of the project.
        config (HarnessConfig): The validated ``harness.yaml``.
        version (str): The version of the release.
        out_dir (Path): The folder the artefacts' files are gathered in.
        records (List[ReleaseArtefactRecord]): The records of the built files of the release.
        name (str): The name of the artefact to publish.
        index (ArtefactIndex): Where the published files are looked up.
        environment (Mapping[str, str]): The variables the secret is read from, given to the publish process.
        packs (PackSet): The language packs of the configuration.
        decision (Optional[PublicationDecision]): What was decided, set by ``run``.
        published (List[ReleaseArtefactRecord]): The records of the artefact after ``run``, ``PUBLISHED`` or
            ``FAILED``.
        logger (Logger): Logger instance.

    Notes:
        - **The secret's value is never logged, printed or recorded**, nor is the output of the publish command.
        - An artefact with no credential key needs no secret.
        - **An artefact with a publish step and no record is refused**, never skipped.
        - Processes run only through ``FixedCommandFactory``.
    """

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        version: str,
        out_dir: Path,
        records: Sequence[ReleaseArtefactRecord],
        name: str,
        index: Optional[ArtefactIndex] = None,
        environment: Optional[Mapping[str, str]] = None,
        packs: Optional[PackSet] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the runnable.

        Args:
            root (Path): The root of the project.
            config (HarnessConfig): The validated ``harness.yaml``.
            version (str): The version of the release.
            out_dir (Path): The folder the artefacts' files are gathered in.
            records (Sequence[ReleaseArtefactRecord]): The records of the built files of the release.
            name (str): The name of the artefact to publish.
            index (Optional[ArtefactIndex]): The index, a ``FolderIndex`` of the root when ``None``.
            environment (Optional[Mapping[str, str]]): The variables, ``os.environ`` when ``None``.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.config = config
        self.version = version
        self.out_dir = out_dir
        self.records = list(records)
        self.name = name
        self.index = index if index else FolderIndex(root)
        self.environment = os.environ if environment is None else environment
        self.packs = packs if packs else PackSet()
        self.decision: Optional[PublicationDecision] = None
        self.published: List[ReleaseArtefactRecord] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _step(self) -> Optional[CiStep]:
        """Find the publish step of the artefact.

        Returns:
            Optional[CiStep]: The step, ``None`` when the artefact is not published or has no publish step.

        Raises:
            SEReleaseVersionRefused: If the version is not written ``x.y.z``.
            SEArtefactPackMissingError: If the pack of a published package gives no publish command.
        """
        publication = ArtefactPublication()
        wanted = publication.PUBLISH_PREFIX + self.name
        steps = publication.publish_steps(self.config, self.version, self.packs.packs(self.config))
        found = next((step for step in steps if step.name == wanted), None)
        self.logger.debug("The artefact %s has %s publish step.", self.name, "a" if found else "no")
        return found

    def _marked(self, records: Sequence[ReleaseArtefactRecord], state: ArtefactState) -> List[ReleaseArtefactRecord]:
        """Copy records with a state, a published one getting its address.

        Args:
            records (Sequence[ReleaseArtefactRecord]): The records of the artefact.
            state (ArtefactState): The state to give them.

        Returns:
            List[ReleaseArtefactRecord]: The copies.
        """
        published = state is ArtefactState.PUBLISHED
        self.logger.debug("Marking %d files of %s as %s.", len(records), self.name, state.value)
        return [
            record.model_copy(update={"state": state, "address": record.publish_to if published else None})
            for record in records
        ]

    def _check_secret(self) -> None:
        """Check that the secret of the artefact is in the environment.

        Raises:
            SEReleaseSecretMissing: If the artefact has a credential key and its variable is unset or empty.
        """
        entries = self.config.release.artefacts if self.config.release else []
        key = next((entry.credential_key for entry in entries if entry.name == self.name), None)
        if key is None:
            self.logger.debug("The artefact %s needs no secret.", self.name)
            return
        variable = ArtefactPublication().secret_name(key)
        if not self.environment.get(variable):
            self.logger.error("The secret of the credential-key %s is missing.", key)
            raise SEReleaseSecretMissing(
                f"The secret of the credential-key {key} is missing.",
                f"Set the environment variable {variable}, and publish again.",
            )
        self.logger.debug("The secret of %s is set.", self.name)

    async def _decide(self, records: Sequence[ReleaseArtefactRecord]) -> PublicationDecision:
        """Decide from the index whether the artefact is published.

        Args:
            records (Sequence[ReleaseArtefactRecord]): The records of the artefact.

        Returns:
            PublicationDecision: ``SKIP`` when every file is published with its checksum, else ``PUBLISH``.

        Raises:
            SEReleasePublicationRefused: If a file is published with another checksum.
        """
        publication = ArtefactPublication()
        decisions: List[PublicationDecision] = []
        for record in records:
            decision = publication.decide(record.sha256, await self.index.sha256(record, self.version))
            if decision is PublicationDecision.REFUSE:
                self.decision = decision
                self.logger.error("The file %s is published with another checksum.", record.file)
                raise SEReleasePublicationRefused(
                    f"The file {record.file} of {self.version} is published with another checksum.",
                    "Release a new version, since a published file is never overwritten.",
                )
            decisions.append(decision)
        skipped = all(decision is PublicationDecision.SKIP for decision in decisions)
        self.logger.debug("Looked up %d files of %s.", len(decisions), self.name)
        return PublicationDecision.SKIP if skipped else PublicationDecision.PUBLISH

    async def _publish(self, step: CiStep) -> None:
        """Run the publish step of the artefact.

        Args:
            step (CiStep): The publish step.

        Raises:
            SEReleasePublicationFailed: If the step cannot start or ends with another code than zero.
        """
        command = FixedCommandFactory(step.arguments, self.root / step.working_folder, self.environment).create()
        try:
            await command.execute()
        except SEFixedCommandUnstartable as error:
            self.logger.error("The step %s cannot start.", step.name)
            raise SEReleasePublicationFailed(
                f"The step {step.name} cannot start.",
                "Install its program, and check its folder.",
            ) from error
        code = command.result.exit_code if command.result is not None else -1
        if code != 0:
            self.logger.error("The step %s ended with exit code %d.", step.name, code)
            raise SEReleasePublicationFailed(
                f"The step {step.name} ended with exit code {code}.",
                "Run the step on this machine, correct it, and publish again.",
            )
        self.logger.info("Ran the step %s.", step.name)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Acquire nothing: the publish process is started by ``run``."""
        self.logger.debug("Initialised the publication of %s.", self.name)

    async def run(self) -> None:
        """Publish the artefact unless every one of its files is already published.

        Raises:
            SEReleasePublicationRefused: If the artefact has no record, or a file is published with another checksum.
            SEReleaseSecretMissing: If the secret of the artefact is missing.
            SEReleasePublicationFailed: If the publish step fails.
            SEReleaseVersionRefused: If the version is not written ``x.y.z``.
            SEArtefactPackMissingError: If the pack of a published package gives no publish command.
        """
        step = self._step()
        if step is None:
            self.logger.info("The artefact %s has nothing to publish.", self.name)
            return
        records = [record for record in self.records if record.name == self.name]
        if not records:
            self.decision = PublicationDecision.REFUSE
            self.logger.error("The artefact %s has no built file to publish.", self.name)
            raise SEReleasePublicationRefused(
                f"The artefact {self.name} of {self.version} has no built file with a checksum.",
                "Build the artefact and gather its files, then publish again.",
            )
        self.published = self._marked(records, ArtefactState.FAILED)
        decision = await self._decide(records)
        self.decision = decision
        if decision is PublicationDecision.PUBLISH:
            self._check_secret()
            await self._publish(step)
        self.published = self._marked(records, ArtefactState.PUBLISHED)
        self.logger.info("The publication of %s ended with the decision %s.", self.name, decision.value)

    async def close(self) -> None:
        """Release nothing: every process ended with its command."""
        self.logger.debug("Closed the publication of %s.", self.name)
