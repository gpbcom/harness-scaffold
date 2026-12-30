from __future__ import annotations

# Standard library imports
import asyncio
import shlex
import shutil
import tempfile
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.credential.exception import SECredentialError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import CheckState, GitCaller, GitHostCapability
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostNotFoundError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
)
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.model.module.board.release.change.change import ReleaseChange
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.definition.enums import ReleaseDefinitionState
from hscaffold.model.module.board.release.enums import ReleaseOutcome, ReleaseState
from hscaffold.model.module.board.release.record.record import ReleaseRecord
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.module.board.flow import BoardFlow
from hscaffold.module.board.release.artefact.exception import (
    SEArtefactFileMissingError,
    SEArtefactVersionMismatchError,
)
from hscaffold.module.board.release.artefact.step.step import ArtefactSteps
from hscaffold.module.board.release.build.factory.factory import ArtefactBuildFactory
from hscaffold.module.board.release.definition.choice.choice import ReleaseChoice
from hscaffold.module.board.release.definition.listing.listing import ReleaseListing
from hscaffold.module.board.release.document.document import ReleaseDocuments
from hscaffold.module.board.release.exception import (
    SEReleaseBranchNotPushed,
    SEReleaseBuildFailed,
    SEReleaseCredentialMissing,
    SEReleaseReserved,
    SEReleaseSecretMissing,
    SEReleaseSuiteFailed,
    SEReleaseWorkflowRefused,
)
from hscaffold.module.board.release.history.history import ReleaseHistory
from hscaffold.module.board.release.job.job import ReleaseHostJob
from hscaffold.module.board.release.publish.publish import ArtefactPublication
from hscaffold.module.board.release.report.report import ReleaseReports
from hscaffold.module.board.release.suite.factory.factory import ReleaseSuitesFactory
from hscaffold.module.board.release.summary.summary import ReleaseSummary
from hscaffold.module.board.release.version.version import ReleaseVersions
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.ticket.approval.file.file import ApprovalFile
from hscaffold.module.ticket.approval.guard import ApprovalGuard


class ReleaseFlow(BoardFlow):
    """The flow behind ``hscaffold release`` (UC-F6-06, UC-F6-11, FL-F6-03, BR-F6-03).

    Attributes:
        AGENT_VARIABLE (ClassVar[str]): The variable that is set, and not empty, in a process started for an agent.
        CONFIRM_QUESTION (ClassVar[str]): The question that asks to start the release.
        DECLINED (ClassVar[str]): The sentence printed when nothing is started.
        FOLLOW_INTERVAL_S (ClassVar[float]): The wait between two follows of a run, in seconds.
        FOLLOW_TIMEOUT_S (ClassVar[float]): The longest time a run is followed, in seconds.
        INPUT (ClassVar[str]): The name of the input of the release workflow.
        NOT_DONE (ClassVar[Tuple[str, ...]]): The steps a local release leaves to the person.
        UPGRADE (ClassVar[str]): The command that writes the pipeline files again.
        PLAN (ClassVar[str]): The line that gives the last tag, the version and the number of changes.
        NO_TAG (ClassVar[str]): What stands for a last tag when there is none.
        WRITTEN (ClassVar[str]): The line printed for a written file.
        NOT_DONE_LINE (ClassVar[str]): The line printed for a step that is not done.
        COMMANDS (ClassVar[Tuple[str, ...]]): The Git commands a person types, with their placeholders.
        COMMANDS_TITLE (ClassVar[str]): The line that introduces the Git commands.
        STATE_LINE (ClassVar[str]): The line printed for the state of a followed run.
        KEEP_APPROVAL (ClassVar[str]): The line that asks the person to keep the approval of a release on the host.
        TIMED_OUT (ClassVar[str]): The line printed when the follow time is over.
        DEFINITION_LINE (ClassVar[str]): The line that gives how the release of a definition ended.
        PUBLISH_LINE (ClassVar[str]): The line printed for a publication a local release leaves to the person.
        version (Optional[str]): The version asked for, ``None`` for the next minor one.
        dry_run (bool): Whether nothing is started or written.
        local (bool): Whether the release is made on this machine even on a host with workflows.
        host (Optional[GitHostAdapter]): The host given, ``None`` until the flow asks for it.
        packs (Optional[PackSet]): The language packs, ``None`` for a new set.
        guard (Optional[ApprovalGuard]): The approval guard, ``None`` for one built from the configuration.
        listing (bool): Whether the releases of the roadmap are only listed.
        logger (Logger): The logger of the flow.

    Notes:
        - **An agent never starts a release**, and the person confirms a release on the host (REQ-T08-04).
        - **A listing starts nothing**, so an agent may list the releases (UC-F6-10, BR-F6-10).
        - **The flow never commits, merges, tags, pushes or creates a branch** (BR-F6-03).
        - No credential is logged or printed.
        - **A release asks the person named for it** in ``team.approvers.release`` before any suite runs or any
          workflow starts (UC-F9-05, BR-F9-02).
        - **A release on the host is approved once, by the person who starts it.** The host's release job, a
          ``--local`` run in the host's CI, asks and records nothing, as its identity is never that person
          (BR-F9-03).
        - With no release defined and no artefact declared, a release is that of UC-F6-06 (D47).
    """

    AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"
    CONFIRM_QUESTION: ClassVar[str] = "Start the release?"
    DECLINED: ClassVar[str] = "Nothing started."
    FOLLOW_INTERVAL_S: ClassVar[float] = 10.0
    FOLLOW_TIMEOUT_S: ClassVar[float] = 3600.0
    INPUT: ClassVar[str] = "version"
    NOT_DONE: ClassVar[Tuple[str, ...]] = ("pull request", "merge", "tag", "publication")
    UPGRADE: ClassVar[str] = "hscaffold upgrade"
    PLAN: ClassVar[str] = "Last tag: {last}. Version: {version}. Changes: {count}."
    NO_TAG: ClassVar[str] = "none"
    WRITTEN: ClassVar[str] = "Wrote {path}."
    NOT_DONE_LINE: ClassVar[str] = "Not done: {step}."
    COMMANDS_TITLE: ClassVar[str] = "Run these commands to finish the release:"
    COMMANDS: ClassVar[Tuple[str, ...]] = (
        "git switch -c release/{version} {development}",
        "git add CHANGELOG.md docs/releases/v{version}",
        'git commit -m "Release v{version}"',
        "git switch {main}",
        "git merge --no-ff release/{version}",
        "git tag v{version}",
        "git switch {development}",
        "git merge --no-ff release/{version}",
        "git branch -d release/{version}",
    )
    STATE_LINE: ClassVar[str] = "Release run {state}: {address}"
    TIMED_OUT: ClassVar[str] = "The release continues on the host: {address}"
    KEEP_APPROVAL: ClassVar[str] = "Commit {path} to keep the approval with the release."
    DEFINITION_LINE: ClassVar[str] = "{version}  {name}  {state}"
    PUBLISH_LINE: ClassVar[str] = "Not done: publish {name}: {command}"

    def __init__(
        self,
        root: Path,
        version: Optional[str] = None,
        dry_run: bool = False,
        local: bool = False,
        host: Optional[GitHostAdapter] = None,
        packs: Optional[PackSet] = None,
        console: Optional[TerminalConsole] = None,
        guard: Optional[ApprovalGuard] = None,
        listing: bool = False,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            version (Optional[str]): The version to release, the next minor one when ``None``.
            dry_run (bool): Start and write nothing.
            local (bool): Release on this machine even when the host has workflows.
            host (Optional[GitHostAdapter]): The Git host, built from the configuration when ``None``.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            guard (Optional[ApprovalGuard]): The approval guard, built from the configuration when ``None``.
            listing (bool): List the releases of the roadmap and start nothing.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.version = version
        self.dry_run = dry_run
        self.local = local
        self.host = host
        self.packs = packs
        self.guard = guard
        self.listing = listing
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _by_agent(self) -> bool:
        """Tell whether the process was started for an agent.

        Returns:
            bool: ``True`` when ``AGENT_VARIABLE`` is set and not empty.
        """
        return bool(self.console.probe.environment.get(self.AGENT_VARIABLE))

    def _refuse_agent(self) -> None:
        """Refuse a release started for an agent.

        Raises:
            SEReleaseReserved: When the process was started for an agent.
        """
        if self._by_agent():
            self.logger.error("An agent started the release.")
            raise SEReleaseReserved(
                "A release is reserved to a person.",
                "Run hscaffold release yourself, from your own terminal.",
            )

    def _in_host_job(self, adapter: GitHostAdapter) -> bool:
        """Tell whether this run is the release job of the host.

        Args:
            adapter (GitHostAdapter): The Git host.

        Returns:
            bool: ``True`` for a ``--local`` run where the variable that the host's CI sets is not empty.
        """
        return self.local and bool(self.console.probe.environment.get(adapter.CI_FLAG))

    def _print_commands(self, config: HarnessConfig, version: str) -> None:
        """Print what a local release does not do, and the Git commands a person types.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            version (str): The version.
        """
        for step in self.NOT_DONE:
            self.console.line(LineKind.SKIPPED, self.NOT_DONE_LINE.format(step=step))
        self.console.line(LineKind.NEXT_STEP, self.COMMANDS_TITLE)
        for command in self.COMMANDS:
            text = command.format(
                version=version, main=config.git.main_branch, development=config.git.development_branch
            )
            self.console.write(text)
        self.logger.debug("Printed %d Git commands.", len(self.COMMANDS))

    def _is_final(self, run: WorkflowRun) -> bool:
        """Tell whether a run is over.

        Args:
            run (WorkflowRun): The run.

        Returns:
            bool: ``True`` unless the run is pending.
        """
        return run.state != CheckState.PENDING

    def _numbers(self, changes: List[ReleaseChange]) -> List[int]:
        """Give the pull request numbers of the changes.

        Args:
            changes (List[ReleaseChange]): The changes.

        Returns:
            List[int]: The numbers, sorted and with no repeat.
        """
        return sorted({change.number for change in changes if change.number is not None})

    def _selected(self, config: HarnessConfig, definition: Optional[ReleaseDefinition]) -> HarnessConfig:
        """Keep only the artefacts that the release builds.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            definition (Optional[ReleaseDefinition]): The release, ``None`` for a release by hand.

        Returns:
            HarnessConfig: The configuration with the selected artefacts of ``release.artefacts``.
        """
        names = ReleaseChoice().artefact_names(definition)
        if config.release is None or names is None:
            self.logger.debug("Every declared artefact is kept.")
            return config
        artefacts = [entry for entry in config.release.artefacts if entry.name in names]
        self.logger.debug("Kept %d artefacts.", len(artefacts))
        return config.model_copy(update={"release": config.release.model_copy(update={"artefacts": artefacts})})

    def _declares_artefacts(self, config: HarnessConfig) -> bool:
        """Tell whether ``harness.yaml`` declares an artefact.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            bool: ``True`` with at least one artefact.
        """
        return bool(config.release and config.release.artefacts)

    def _version(
        self,
        config: HarnessConfig,
        adapter: GitHostAdapter,
        definition: Optional[ReleaseDefinition],
        tags: List[str],
    ) -> str:
        """Choose the version to release.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            adapter (GitHostAdapter): The Git host.
            definition (Optional[ReleaseDefinition]): The chosen release of the roadmap, if any.
            tags (List[str]): The tag names.

        Returns:
            str: The version, written ``x.y.z``.

        Raises:
            SEReleaseVersionRefused: If the version is refused.

        Notes:
            - A tagged version is taken again only where what is missing after its tag can be finished.
        """
        in_job = self._in_host_job(adapter)
        on_host = not self.local and GitHostCapability.WORKFLOWS in adapter.CAPABILITIES
        if definition is not None and (in_job or on_host or f"v{definition.version}" not in tags):
            self.logger.debug("The definition gives the version %s.", definition.version)
            return definition.version
        wanted = definition.version if definition else self.version
        if in_job and wanted and f"v{wanted}" in tags and self._declares_artefacts(config):
            self.logger.debug("The release job finishes the tagged version %s.", wanted)
            return wanted
        return ReleaseVersions().choose(wanted, tags)

    def _print_summary(
        self,
        config: HarnessConfig,
        version: str,
        definition: Optional[ReleaseDefinition],
        changes: List[ReleaseChange],
    ) -> None:
        """Print what will be released, with the commands on a dry run.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            version (str): The version.
            definition (Optional[ReleaseDefinition]): The release of the roadmap, if any.
            changes (List[ReleaseChange]): The changes since the last tag.

        Raises:
            SEArtefactPackMissingError: If a dry run finds no pack for a package artefact.

        Notes:
            - Nothing is printed with no definition and no declared artefact (D47).
        """
        if definition is None and not self._declares_artefacts(config):
            self.logger.debug("There is nothing to summarise.")
            return
        selected = self._selected(config, definition)
        artefacts = selected.release.artefacts if selected.release else []
        tickets = ReleaseListing(self.root, config, self.console).tickets(definition) if definition else []
        commands: List[CiStep] = []
        if self.dry_run and artefacts:
            packs = (self.packs if self.packs else PackSet()).packs(selected)
            commands = ArtefactSteps().steps(selected, version, packs)
            commands += ArtefactPublication().publish_steps(selected, version, packs)
        for line in ReleaseSummary().lines(version, definition, tickets, changes, artefacts, commands):
            self.console.write(line)
        self.logger.info("Printed the summary of the release %s.", version)

    def _print_definition(self, definition: Optional[ReleaseDefinition], state: ReleaseDefinitionState) -> None:
        """Print how the release of a definition ended.

        Args:
            definition (Optional[ReleaseDefinition]): The release of the roadmap, ``None`` for a release by hand.
            state (ReleaseDefinitionState): How it ended.
        """
        if definition is None:
            self.logger.debug("A release by hand has no definition line.")
            return
        line = self.DEFINITION_LINE.format(version=definition.version, name=definition.name, state=state.value)
        self.console.write(line)
        self.logger.info("The release %s is %s.", definition.version, state.value)

    def _print_publications(self, config: HarnessConfig, version: str) -> None:
        """Print the publications a local release leaves to the person.

        Args:
            config (HarnessConfig): The configuration with the artefacts of the release.
            version (str): The version.

        Raises:
            SEArtefactPackMissingError: If no pack gives the publish command of a published package.
        """
        if not self._declares_artefacts(config):
            self.logger.debug("There is no publication to leave.")
            return
        packs = (self.packs if self.packs else PackSet()).packs(config)
        steps = ArtefactPublication().publish_steps(config, version, packs)
        for step in steps:
            name = step.name.removeprefix(ArtefactPublication.PUBLISH_PREFIX)
            self.console.write(self.PUBLISH_LINE.format(name=name, command=shlex.join(step.arguments)))
        self.logger.info("Left %d publications to the person.", len(steps))

    async def _approve(self, config: HarnessConfig, adapter: GitHostAdapter, version: str, head: str) -> Optional[Path]:
        """Ask the person named for releases, and print the line of the approval.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            adapter (GitHostAdapter): The Git host.
            version (str): The version.
            head (str): The head commit of the development branch.

        Returns:
            Optional[Path]: The file that holds the record, from the project root, ``None`` without a team.

        Raises:
            SEApprovalError: When the approval is refused or cannot be recorded.
        """
        guard = self.guard if self.guard else ApprovalGuard(self.root, config, self.console, adapter)
        folder = self.root / ReleaseDocuments.NOTES_FOLDER / f"v{version}"
        record = await guard.approve(ApprovalKind.RELEASE, version, guard.hash_of(head), folder)
        if record is None:
            self.logger.debug("No approval is recorded for the release %s.", version)
            return None
        self.console.line(LineKind.DONE, guard.line(record))
        self.logger.info("Approved the release %s.", version)
        return (folder / ApprovalFile.FILE_NAME).relative_to(self.root)

    async def _artefacts(
        self,
        config: HarnessConfig,
        adapter: GitHostAdapter,
        version: str,
        definition: Optional[ReleaseDefinition],
    ) -> List[ReleaseArtefactRecord]:
        """Build the artefacts of the release here, or gather those the host's job already built.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            adapter (GitHostAdapter): The Git host.
            version (str): The version.
            definition (Optional[ReleaseDefinition]): The release of the roadmap, if any.

        Returns:
            List[ReleaseArtefactRecord]: The records of the built files, none without a declared artefact.

        Raises:
            SEReleaseBuildFailed: If a step fails, or two files have the same name.
            SEArtefactFileMissingError: If an artefact gives no file.
            SEArtefactVersionMismatchError: If a package file gives another version than the release's.
        """
        if not self._declares_artefacts(config):
            self.logger.debug("No artefact is declared.")
            return []
        job = ReleaseHostJob(self.root, config, adapter, self.console, self.console.probe.environment, packs=self.packs)
        names = ReleaseChoice().artefact_names(definition)
        if self._in_host_job(adapter):
            return await job.gather(version, names)
        build = ArtefactBuildFactory(
            self.root, config, version, job.out_dir(version), names, run_steps=True, packs=self.packs
        ).create()
        await build.execute()
        self.logger.info("Built %d artefact files.", len(build.records))
        return build.records

    async def _write(
        self,
        config: HarnessConfig,
        adapter: GitHostAdapter,
        version: str,
        last_tag: Optional[str],
        head: str,
        definition: Optional[ReleaseDefinition],
    ) -> List[str]:
        """Run the suites, build the artefacts and write the documents.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            adapter (GitHostAdapter): The Git host.
            version (str): The version.
            last_tag (Optional[str]): The last tag, if any.
            head (str): The head commit of the development branch.
            definition (Optional[ReleaseDefinition]): The release of the roadmap, if any.

        Returns:
            List[str]: The relative paths written.

        Raises:
            SEReleaseSuiteFailed: If a suite failed, and nothing is written.
            SEReleaseBuildFailed: If a build failed, and nothing is written.
            SEArtefactFileMissingError: If an artefact gives no file, and nothing is written.
            SEArtefactVersionMismatchError: If a file has another version, and nothing is written.
        """
        history = ReleaseHistory(self.root)
        changes = await history.changes(last_tag, config.git.development_branch)
        folder = Path(tempfile.mkdtemp(prefix="hscaffold-release-"))
        try:
            suites = ReleaseSuitesFactory(self.root, config, folder, self.packs).create()
            await suites.execute()
            reports = ReleaseReports()
            results = reports.read(folder, suites.names)
            verdict = reports.verdict(results)
            artefacts: List[ReleaseArtefactRecord] = []
            if verdict == ReleaseOutcome.PASSED:
                artefacts = await self._artefacts(config, adapter, version, definition)
            documents = ReleaseDocuments(self.root)
            notes, report, raw = documents.paths(version)
            record = ReleaseRecord(
                version=version,
                tag=f"v{version}",
                branch=f"release/{version}",
                from_commit=head,
                last_tag=last_tag,
                suites=results,
                verdict=verdict,
                changes=changes,
                notes_path=notes,
                report_path=report,
                raw_reports_dir=raw,
                pull_requests=self._numbers(changes),
                definition=definition.version if definition else None,
                artefacts=artefacts,
                state=ReleaseState.WRITTEN,
            )
            tickets = ReleaseListing(self.root, config, self.console).tickets(definition) if definition else []
            written = await asyncio.to_thread(documents.write, record, folder, definition, tickets)
        except (
            SEReleaseSuiteFailed,
            SEReleaseBuildFailed,
            SEArtefactFileMissingError,
            SEArtefactVersionMismatchError,
        ) as error:
            self._print_definition(definition, ReleaseDefinitionState.FAILED)
            self.logger.error("The release %s failed (%s).", version, type(error).__name__)
            raise
        finally:
            shutil.rmtree(folder, ignore_errors=True)
        self.logger.info("Wrote %d release documents.", len(written))
        return written

    async def _after_tag(
        self,
        config: HarnessConfig,
        adapter: GitHostAdapter,
        version: str,
        definition: Optional[ReleaseDefinition],
    ) -> None:
        """Attach the files to the host's release, or publish the artefact the job names.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            adapter (GitHostAdapter): The Git host.
            version (str): The version, already tagged.
            definition (Optional[ReleaseDefinition]): The release of the roadmap, if any.

        Raises:
            SEReleasePublicationRefused: If a file is published with another checksum.
            SEReleasePublicationFailed: If the publish step fails.
            SEReleaseSecretMissing: If the secret of the artefact is missing.
        """
        job = ReleaseHostJob(self.root, config, adapter, self.console, self.console.probe.environment, packs=self.packs)
        names = ReleaseChoice().artefact_names(definition)
        artefact = job.artefact()
        if artefact is None:
            path = self.root / ReleaseDocuments(self.root).paths(version)[0]
            notes = ""
            if path.is_file():
                notes = TextFile().read(path)
            else:
                self.logger.warning("The release %s has no notes file.", version)
            await job.attach(version, notes, names)
        elif names is None or artefact in names:
            await job.publish(version, artefact, names)
        else:
            self.logger.info("The artefact %s is not part of the release %s.", artefact, version)
        self.logger.info("Ran the step after the tag of %s.", version)

    async def _local(
        self,
        config: HarnessConfig,
        adapter: GitHostAdapter,
        version: str,
        last_tag: Optional[str],
        head: str,
        definition: Optional[ReleaseDefinition],
    ) -> None:
        """Release here: write the documents and print what is left, or finish a tagged release in the host's job.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            adapter (GitHostAdapter): The Git host.
            version (str): The version.
            last_tag (Optional[str]): The last tag, if any.
            head (str): The head commit of the development branch.
            definition (Optional[ReleaseDefinition]): The release of the roadmap, if any.

        Raises:
            SEApprovalError: When the approval is refused or cannot be recorded.
        """
        in_job = self._in_host_job(adapter)
        if in_job and f"v{version}" in await ReleaseHistory(self.root).tags():
            await self._after_tag(config, adapter, version, definition)
            return
        if in_job:
            self.logger.info("The release job of the host asks no approval, the person gave it when starting it.")
        else:
            await self._approve(config, adapter, version, head)
        written = await self._write(config, adapter, version, last_tag, head, definition)
        for path in written:
            self.console.line(LineKind.DONE, self.WRITTEN.format(path=path))
        self._print_commands(config, version)
        if not in_job:
            self._print_publications(self._selected(config, definition), version)
            self._print_definition(definition, ReleaseDefinitionState.RELEASED)
        self.logger.info("Ran the local release of %s.", version)

    async def _check_access(self, adapter: GitHostAdapter) -> None:
        """Check that the person's credential works.

        Args:
            adapter (GitHostAdapter): The Git host.

        Raises:
            SEReleaseCredentialMissing: When the credential is missing or refused.
        """
        try:
            await asyncio.to_thread(adapter.check_access)
        except (SEGitHostUnauthorizedError, SECredentialError) as error:
            self.logger.error("The credential cannot be used (%s).", type(error).__name__)
            raise SEReleaseCredentialMissing(
                "The credential of the host is missing or refused.",
                "Create your own credential on the host, as it is yours to create.",
            ) from error

    async def _check_secrets(self, adapter: GitHostAdapter, config: HarnessConfig) -> None:
        """Check that the host holds the secret of every published artefact.

        Args:
            adapter (GitHostAdapter): The Git host.
            config (HarnessConfig): The validated ``harness.yaml``.

        Raises:
            SEReleaseSecretMissing: If a secret is missing, or the host cannot say whether it exists.
        """
        publication = ArtefactPublication()
        for key in publication.credential_keys(config):
            found = await asyncio.to_thread(adapter.secret_exists, publication.secret_name(key))
            if found is not True:
                self.logger.error("The secret of a credential-key is missing or unknown.")
                raise SEReleaseSecretMissing(
                    f"The host is not known to hold the secret of the credential-key {key}.",
                    "Create the secret on the host yourself, then release again.",
                )
        self.logger.debug("Checked the secrets of the publications.")

    async def _confirmed(self) -> bool:
        """Ask the person to start the release.

        Returns:
            bool: ``True`` only when the person answered yes.
        """
        try:
            answer = ConfirmPrompt(self.console, self.CONFIRM_QUESTION, "--yes", default=False).ask()
        except SETerminalNonInteractiveError:
            self.logger.warning("The question ended with no usable answer, which is read as no.")
            answer = ConfirmAnswer.NO
        return answer == ConfirmAnswer.YES

    async def _start(self, adapter: GitHostAdapter, config: HarnessConfig, version: str) -> Optional[WorkflowRun]:
        """Start the release workflow on the development branch.

        Args:
            adapter (GitHostAdapter): The Git host.
            config (HarnessConfig): The validated ``harness.yaml``.
            version (str): The version.

        Returns:
            Optional[WorkflowRun]: The run, ``None`` when the host degraded and its ``instead`` was printed.

        Raises:
            SEReleaseWorkflowRefused: When the host refuses or does not find the workflow.
        """
        files = adapter.pipeline_files(config)
        if isinstance(files, Degradation):
            self.console.line(LineKind.WARNING, f"{files.reason} {files.instead}")
            return None
        path = files[0].path
        try:
            started = await asyncio.to_thread(
                adapter.start_workflow,
                PurePosixPath(path).name,
                config.git.development_branch,
                {self.INPUT: version},
            )
        except (SEGitHostRefusedError, SEGitHostNotFoundError) as error:
            self.logger.error("The host did not start the workflow (%s).", type(error).__name__)
            raise SEReleaseWorkflowRefused(
                f"The host did not start the release workflow {path}.",
                f"Check that the file is on the host, or run {self.UPGRADE}.",
            ) from error
        if isinstance(started, Degradation):
            self.logger.warning("The host degraded %s: %s", started.operation, started.reason)
            self.console.line(LineKind.WARNING, f"{started.reason} {started.instead}")
            return None
        return started

    async def _follow(self, adapter: GitHostAdapter, run: WorkflowRun) -> bool:
        """Follow a run until it is over or the time is out.

        Args:
            adapter (GitHostAdapter): The Git host.
            run (WorkflowRun): The run started.

        Returns:
            bool: ``True`` only when the run is followed to its success.

        Raises:
            SEReleaseSuiteFailed: When the run failed.
        """
        loop = asyncio.get_running_loop()
        deadline = loop.time() + self.FOLLOW_TIMEOUT_S
        current = run
        while True:
            followed = await asyncio.to_thread(adapter.follow_run, current)
            if isinstance(followed, Degradation):
                self.logger.warning("The host degraded %s: %s", followed.operation, followed.reason)
                self.console.line(LineKind.WARNING, f"{followed.reason} {followed.instead}")
                return False
            current = followed
            if self._is_final(current):
                break
            if loop.time() >= deadline:
                self.logger.warning("The follow time of the run is over.")
                self.console.line(LineKind.WARNING, self.TIMED_OUT.format(address=current.address))
                return False
            await asyncio.sleep(self.FOLLOW_INTERVAL_S)
        self.console.line(
            LineKind.INFORMATION, self.STATE_LINE.format(state=current.state.value, address=current.address)
        )
        if current.state == CheckState.FAILURE:
            self.logger.error("The release run %s failed.", current.id)
            raise SEReleaseSuiteFailed(
                f"The release run failed: {current.address}.",
                "Fix the failing step on the host, then release again.",
            )
        return current.state == CheckState.SUCCESS

    async def _on_host(
        self,
        adapter: GitHostAdapter,
        config: HarnessConfig,
        version: str,
        definition: Optional[ReleaseDefinition],
    ) -> None:
        """Start the release workflow on the host, after the confirmation, and follow it.

        Args:
            adapter (GitHostAdapter): The Git host.
            config (HarnessConfig): The validated ``harness.yaml``.
            version (str): The version.
            definition (Optional[ReleaseDefinition]): The release of the roadmap, if any.

        Raises:
            SEReleaseSecretMissing: When the secret of a publication is not on the host.
            SEReleaseSuiteFailed: When the run failed.
            SEReleaseBranchNotPushed: When the development branch is not on the remote.
            SEApprovalError: When the approval is refused or cannot be recorded.
        """
        await self._check_access(adapter)
        if not await ReleaseHistory(self.root).pushed(config.git.development_branch):
            self.logger.error("The branch %s is not pushed.", config.git.development_branch)
            raise SEReleaseBranchNotPushed(
                f"The branch {config.git.development_branch} is not on the remote.",
                "Push it, then release again.",
            )
        await self._check_secrets(adapter, config)
        if not await self._confirmed():
            self.console.line(LineKind.INFORMATION, self.DECLINED)
            return
        head = await ReleaseHistory(self.root).head(config.git.development_branch)
        approvals = await self._approve(config, adapter, version, head)
        if approvals is not None:
            self.console.line(LineKind.NEXT_STEP, self.KEEP_APPROVAL.format(path=approvals.as_posix()))
        run = await self._start(adapter, config, version)
        if run is None:
            return
        self.logger.info("Started the release workflow of %s.", version)
        try:
            succeeded = await self._follow(adapter, run)
        except SEReleaseSuiteFailed:
            self._print_definition(definition, ReleaseDefinitionState.FAILED)
            self.logger.error("The release run of %s failed.", version)
            raise
        if succeeded:
            self._print_definition(definition, ReleaseDefinitionState.RELEASED)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def release(self) -> int:
        """Release a version on the host, or write its files here, or list the releases of the roadmap.

        Returns:
            int: ``0`` on success, on a dry run, on a declined confirmation, on a degradation and on a time-out.
                A listing gives ``1`` when the releases page is refused.

        Raises:
            SEReleaseDefinitionPageUnreadable: If the releases page of a listing cannot be read.
            SEReleaseReserved: If an agent started the process.
            SEReleaseVersionRefused: If the version is refused.
            SEReleaseCredentialMissing: If the person's credential is missing or refused.
            SEReleaseBranchNotPushed: If the development branch is not on the remote.
            SEReleaseWorkflowRefused: If the host refuses the workflow.
            SEReleaseSuiteFailed: If a suite or the host run failed.
            SEReleaseNotReached: If the release asked for is not reached.
            SEReleaseOutOfOrder: If an earlier release is to be made first.
            SEReleaseSecretMissing: If the secret of a publication is not on the host.
            SEReleaseBuildFailed: If an artefact cannot be built.
            SEArtefactFileMissingError: If an artefact gives no file.
            SEArtefactVersionMismatchError: If a package file has another version than the release's.
            SEReleaseReportMissing: If a suite left no report.
            SEBoardConfigRefused: If ``harness.yaml`` cannot be used.
            SEBoardModuleOff: If the board module is off.
            SEApprovalByAgent: If an agent asks for the approval.
            SEApprovalCredentialMissing: If the person's credential is missing.
            SEApprovalNotInTeam: If the person is not in the team.
            SEApprovalNotNamed: If the person is not named for releases.
            SEApprovalUnreadable: If the approvals file cannot be read.
            SEApprovalUnwritable: If the approvals file cannot be written.
        """
        config = self.harness()
        if self.listing:
            code = await ReleaseListing(self.root, config, self.console).show()
            self.logger.info("Listed the releases of the roadmap.")
            return code
        self._refuse_agent()
        adapter = self.host if self.host else AdapterLookup().git_host(config, GitCaller.PERSON)
        history = ReleaseHistory(self.root)
        tags = await history.tags()
        last_tag = ReleaseVersions().last_tag(tags)
        statuses = await ReleaseListing(self.root, config, self.console).statuses()
        status = ReleaseChoice().choose(statuses, self.version) if statuses is not None else None
        definition = status.definition if status else None
        version = self._version(config, adapter, definition, tags)
        development = config.git.development_branch
        changes = await history.changes(last_tag, development)
        last = last_tag if last_tag else self.NO_TAG
        self.console.line(LineKind.INFORMATION, self.PLAN.format(last=last, version=version, count=len(changes)))
        self._print_summary(config, version, definition, changes)
        if self.dry_run:
            self.logger.info("Dry run of the release %s.", version)
            return ExitCode.SUCCESS
        if self.local or GitHostCapability.WORKFLOWS not in adapter.CAPABILITIES:
            await self._local(config, adapter, version, last_tag, await history.head(development), definition)
        else:
            await self._on_host(adapter, config, version, definition)
        self.logger.info("Released %s.", version)
        return ExitCode.SUCCESS
