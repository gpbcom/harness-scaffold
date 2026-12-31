from __future__ import annotations

# Standard library imports
import os
import uuid
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple, Union

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.engine.managed.layer.merge.merge import ThreeWayPackMerge
from hscaffold.extension.registry.source.exception import (
    SEPackSourceEngineRangeError,
    SEPackSourceNotNeutralError,
    SEPackSourceSignatureError,
)
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.engine.managed.layer.enums import OverlapChoice
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.engine.managed.layer.overlap.overlap import PackOverlap
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.preview import PackPreview
from hscaffold.model.module.lifecycle.workflow.change.change import PackChange
from hscaffold.model.module.lifecycle.workflow.plan.plan import WorkflowUpdatePlan
from hscaffold.model.module.lifecycle.workflow.refusal.enums import PackRefusalReason
from hscaffold.model.module.lifecycle.workflow.refusal.refusal import PackRefusal
from hscaffold.module.lifecycle.approval.approval import WriteApproval
from hscaffold.module.lifecycle.workflow.difference.difference import PackDifference
from hscaffold.module.lifecycle.workflow.exception import (
    SEWorkflowAmbiguousPack,
    SEWorkflowNoPrevious,
    SEWorkflowNotPinned,
    SEWorkflowSnapshotFailed,
)
from hscaffold.module.lifecycle.workflow.extension.extension import WorkflowExtension
from hscaffold.module.lifecycle.workflow.preview.preview import WorkflowUpdatePreview
from hscaffold.module.lifecycle.workflow.snapshot.snapshot import PackSnapshot


class WorkflowUpdate:
    """Preview, confirm, pin and roll back the workflow packs and model catalogues (UC-F3-08, D43).

    Attributes:
        COMMAND (ClassVar[str]): The command named when there is no terminal to confirm.
        QUESTION (ClassVar[str]): The question asked before anything is written.
        OVERLAP_QUESTION (ClassVar[str]): The question asked about one overlap of a merge.
        ANSWER_FROM (ClassVar[str]): What answers an overlap question, since no option does.
        OVERLAPS_WAIT (ClassVar[str]): The line printed when nobody can answer the overlaps.
        KINDS (ClassVar[Tuple[PackKind, ...]]): The kinds of pack the command updates.
        root (Path): The project root.
        engine_version (Optional[str]): The engine's version, ``None`` to read the installed one.
        dry_run (bool): Whether to stop after the preview.
        assume_yes (bool): Whether ``--yes`` was given.
        console (TerminalConsole): The console everything is printed through.
        source (PackSource): What fetches, verifies and pins the packs.
        difference (PackDifference): What tells what an offered pack changes.
        snapshot (PackSnapshot): What puts the lock and the store back when a write fails.
        extensions (WorkflowExtension): What reads, merges and writes the team's extensions.
        merger (ThreeWayPackMerge): What settles a merge on the person's answers.
        view (WorkflowUpdatePreview): What prints the preview.
        approval (WriteApproval): What asks the person before a write.
        logger (Logger): The logger of the class.

    Notes:
        - It never writes ``harness.yaml`` and never reinstalls the engine.
        - Only an update merges the team's extensions: a rollback leaves them as they are.
        - **The source of a pack is never logged.**
    """

    COMMAND: ClassVar[str] = "workflow update"
    QUESTION: ClassVar[str] = "Write the new pins to the lock?"
    OVERLAP_QUESTION: ClassVar[str] = "Overlap in {name}, {key} {setting}: which to keep?"
    ANSWER_FROM: ClassVar[str] = "an interactive terminal"
    OVERLAPS_WAIT: ClassVar[str] = (
        "Nothing written: the overlaps wait for you. Run hscaffold {command} in a terminal, without --yes."
    )
    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.CATALOGUE, PackKind.WORKFLOW)

    def __init__(
        self,
        root: Path,
        engine_version: Optional[str] = None,
        dry_run: bool = False,
        assume_yes: bool = False,
        console: Optional[TerminalConsole] = None,
        source: Optional[PackSource] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow, reading nothing.

        Args:
            root (Path): The project root.
            engine_version (Optional[str]): The engine's version, the installed one when ``None``.
            dry_run (bool): Whether to stop after the preview.
            assume_yes (bool): Whether ``--yes`` was given.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            source (Optional[PackSource]): The pack source, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.engine_version = engine_version
        self.dry_run = dry_run
        self.assume_yes = assume_yes
        self.console = console if console else TerminalConsole()
        self.source = source if source else PackSource(root, engine_version)
        self.difference = PackDifference(engine_version)
        self.snapshot = PackSnapshot(root)
        self.extensions = WorkflowExtension(root, engine_version, source=self.source)
        self.merger = ThreeWayPackMerge()
        self.view = WorkflowUpdatePreview(self.console)
        self.approval = WriteApproval(self.console, assume_yes)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refusal(self, pin: PackPin, reason: PackRefusalReason, detail: str) -> PackRefusal:
        """Refuse the update of one pack.

        Args:
            pin (PackPin): The pin in force.
            reason (PackRefusalReason): Why the update is refused.
            detail (str): The cause shown to the person.

        Returns:
            PackRefusal: The refusal.
        """
        self.logger.warning("Refused the %s pack %s: %s.", pin.kind.value, pin.name, reason.value)
        return PackRefusal(kind=pin.kind, name=pin.name, reason=reason, detail=detail)

    def _rollback_pin(self, name: str) -> Tuple[PackPin, str]:
        """Find the one pin a rollback names, and the version it goes back to.

        Args:
            name (str): The name of the pack.

        Returns:
            Tuple[PackPin, str]: The pin and its previous version.

        Raises:
            SEWorkflowNotPinned: If no workflow pack or catalogue of that name is pinned.
            SEWorkflowAmbiguousPack: If both a workflow pack and a catalogue have that name.
            SEWorkflowNoPrevious: If the pin has no previous version.
        """
        pins = [pin for pin in self.source.pinned() if pin.kind in self.KINDS and pin.name == name]
        if not pins:
            self.logger.error("No pack of the name given is pinned.")
            raise SEWorkflowNotPinned(
                f"No workflow pack or catalogue named {name} is pinned.",
                "Give the name of a pack the lock holds.",
            )
        if len(pins) > 1:
            self.logger.error("The name %s is pinned as two kinds of pack.", name)
            raise SEWorkflowAmbiguousPack(
                f"The name {name} is pinned both as a workflow pack and as a catalogue.",
                "Run hscaffold workflow update to move them, or rename one of the two packs.",
            )
        pin = pins[0]
        if pin.previous is None:
            self.logger.error("The pack %s has no previous version.", name)
            raise SEWorkflowNoPrevious(
                f"The pack {name} has no previous version in the lock.",
                "Roll back only a pack that was updated.",
            )
        self.logger.debug("The pack %s goes back to %s.", name, pin.previous)
        return pin, pin.previous

    def _answerable(self) -> bool:
        """Tell whether a person can be asked about an overlap.

        Returns:
            bool: ``True`` with a terminal and without ``--yes``.
        """
        return not self.assume_yes and self.console.probe.is_interactive()

    def _choice(self, name: str, overlap: PackOverlap) -> OverlapChoice:
        """Ask the person which side of one overlap to keep, the extension's by default.

        Args:
            name (str): The name of the extension.
            overlap (PackOverlap): The overlap.

        Returns:
            OverlapChoice: The side chosen.

        Raises:
            SETerminalNonInteractiveError: If the input ends before an answer.
        """
        question = self.OVERLAP_QUESTION.format(name=name, key=overlap.key, setting=overlap.setting)
        choices = [OverlapChoice.KEEP_EXTENSION.value, OverlapChoice.TAKE_BASE.value]
        prompt = ChoicePrompt(self.console, question, self.ANSWER_FROM, choices, default=choices[0])
        choice = OverlapChoice(prompt.ask())
        self.logger.debug("Chose %s for an overlap of %s.", choice.value, name)
        return choice

    def _merged(self, plan: WorkflowUpdatePlan) -> WorkflowUpdatePlan:
        """Add to a plan the merges of the team's extensions, discarding its checkouts on a failure.

        Args:
            plan (WorkflowUpdatePlan): The plan of the offered updates.

        Returns:
            WorkflowUpdatePlan: The plan with its merges.

        Raises:
            SEException: The error of a merge, once the checkouts are removed.
        """
        complete = False
        try:
            merges = [merge for change in plan.changes for merge in self.extensions.merges(change)]
            complete = True
        finally:
            if not complete:
                self.logger.warning("A merge failed, so the plan is discarded.")
                self.discard(plan)
        self.logger.info("Merged %d extensions.", len(merges))
        return plan.model_copy(update={"merges": merges})

    def _put_back_extensions(self, previous: Dict[Path, bytes]) -> None:
        """Write each extension file back as it was, through a temporary file.

        Args:
            previous (Dict[Path, bytes]): Each file written and its bytes before the write.

        Raises:
            SEWorkflowSnapshotFailed: If a file cannot be put back, once the others have been tried.
        """
        failed: List[Path] = []
        cause: Optional[OSError] = None
        for path, content in previous.items():
            temporary = path.with_name(f"{path.name}.{uuid.uuid4().hex[:8]}.tmp")
            try:
                try:
                    temporary.write_bytes(content)
                    os.replace(temporary, path)
                finally:
                    temporary.unlink(missing_ok=True)
            except OSError as error:
                self.logger.warning("Cannot put back %s: %s.", path, type(error).__name__)
                failed.append(path)
                cause = error
        if failed:
            names = ", ".join(str(path) for path in failed)
            self.logger.error("Cannot restore the extension files %s.", names)
            raise SEWorkflowSnapshotFailed(
                f"Cannot put back {names}.",
                "Check that you may write to it, then restore it from version control.",
            ) from cause
        self.logger.debug("Put back %d extension files.", len(previous))

    async def _offered(self, pin: PackPin, version: str, taken: List[PackPreview]) -> Union[PackChange, PackRefusal]:
        """Fetch one version of a pinned pack and tell whether it is offered.

        Args:
            pin (PackPin): The pin in force.
            version (str): The version to fetch.
            taken (List[PackPreview]): The previews taken so far, to which this one is added.

        Returns:
            Union[PackChange, PackRefusal]: The change offered, or why it is refused.
        """
        try:
            preview = await self.source.preview(pin.kind, pin.source, version)
        except SEPackSourceSignatureError as error:
            return self._refusal(pin, PackRefusalReason.SIGNATURE, error.cause)
        except SEPackSourceEngineRangeError as error:
            return self._refusal(pin, PackRefusalReason.ENGINE_RANGE, error.cause)
        except SEPackSourceNotNeutralError as error:
            return self._refusal(pin, PackRefusalReason.NOT_NEUTRAL, error.cause)
        taken.append(preview)
        if pin.signed and not preview.pin.signed:
            self.source.discard(preview)
            detail = f"The version {version} is unsigned, and the pinned version {pin.version} is signed."
            return self._refusal(pin, PackRefusalReason.UNSIGNED, detail)
        stored = self.source.store.folder(pin.kind, pin.name)
        differences = self.difference.of(pin.kind, pin.name, stored, preview.checkout)
        self.logger.info("Offered the %s pack %s at %s.", pin.kind.value, pin.name, version)
        return PackChange(preview=preview, current=pin, differences=differences)

    async def _planned(self, wanted: List[Tuple[PackPin, str]]) -> WorkflowUpdatePlan:
        """Fetch each wanted version into a plan, leaving no checkout behind on a failure.

        Args:
            wanted (List[Tuple[PackPin, str]]): Each pin with the version to fetch.

        Returns:
            WorkflowUpdatePlan: The changes offered and the packs refused.
        """
        taken: List[PackPreview] = []
        complete = False
        try:
            offers = [await self._offered(pin, version, taken) for pin, version in wanted]
            plan = WorkflowUpdatePlan(
                changes=[offer for offer in offers if isinstance(offer, PackChange)],
                refusals=[offer for offer in offers if isinstance(offer, PackRefusal)],
            )
            complete = True
        finally:
            if not complete:
                self.logger.warning("The plan failed, so %d previews are discarded.", len(taken))
                for preview in taken:
                    self.source.discard(preview)
        self.logger.info("Planned %d updates and %d refusals.", len(plan.changes), len(plan.refusals))
        return plan

    ############################
    # Publicly Exposed Methods #
    ############################

    def apply(self, plan: WorkflowUpdatePlan, extensions: Sequence[PackExtension] = ()) -> List[PackPin]:
        """Install every change of a plan and write the settled extensions, as one write.

        Args:
            plan (WorkflowUpdatePlan): The plan the person approved.
            extensions (Sequence[PackExtension]): The extensions to write once the pins are installed.

        Returns:
            List[PackPin]: The pins installed.

        Raises:
            SEException: The error of a write, once the lock, the store and the extension files are back.
            OSError: The error of a write, once the lock, the store and the extension files are back.
            SEWorkflowSnapshotFailed: If something cannot be copied or put back.
        """
        pins: List[PackPin] = []
        previous = {path: path.read_bytes() for path in [self.extensions.path(item.name) for item in extensions]}
        written: Dict[Path, bytes] = {}
        try:
            self.snapshot.take([change.current for change in plan.changes])
            try:
                for change in plan.changes:
                    pins.append(self.source.install(change.preview, change.preview.pin.name))
                for extension in extensions:
                    self.extensions.write(extension)
                    path = self.extensions.path(extension.name)
                    written[path] = previous[path]
            except (SEException, OSError) as error:
                self.logger.error("The update failed with %s, so the files are put back.", type(error).__name__)
                try:
                    self._put_back_extensions(written)
                finally:
                    self.snapshot.restore()
                raise
        finally:
            self.snapshot.discard()
        self.logger.info("Installed %d packs and wrote %d extensions.", len(pins), len(written))
        return pins

    def discard(self, plan: WorkflowUpdatePlan) -> None:
        """Remove the checkouts a plan still holds.

        Args:
            plan (WorkflowUpdatePlan): The plan.
        """
        held = [change.preview for change in plan.changes if change.preview.checkout.exists()]
        for preview in held:
            self.source.discard(preview)
        self.logger.debug("Discarded %d checkouts of the plan.", len(held))

    def settle(self, plan: WorkflowUpdatePlan) -> Optional[List[PackExtension]]:
        """Ask the person about each overlap and build the extensions to write.

        Args:
            plan (WorkflowUpdatePlan): The plan the person approved.

        Returns:
            Optional[List[PackExtension]]: One extension for each merge, on its newer base, or ``None`` when there is
                an overlap and nobody can answer it.

        Raises:
            SETerminalNonInteractiveError: If the input ends before an answer.
            SEPackExtensionInvalidBase: If an offered version is no dotted numeric version.

        Notes:
            - A leading ``v`` of the offered tag is left out of the base written.
        """
        if plan.overlaps and not self._answerable():
            self.logger.warning("Nobody can answer %d overlaps.", plan.overlaps)
            return None
        settled: List[PackExtension] = []
        for merged in plan.merges:
            choices = [self._choice(merged.extension.name, overlap) for overlap in merged.merge.overlaps]
            version = merged.version.removeprefix("v")
            settled.append(self.merger.settle(merged.merge, merged.extension, choices, version))
        self.logger.info("Settled %d extensions.", len(settled))
        return settled

    async def plan(self) -> WorkflowUpdatePlan:
        """Fetch the newest version of each pinned workflow pack and catalogue that has another one.

        Returns:
            WorkflowUpdatePlan: The changes offered, the packs refused and the extensions merged.

        Raises:
            SEException: The error of a merge, once the checkouts are removed.

        Notes:
            - It writes nothing but the temporary checkouts, which ``discard`` removes.
        """
        wanted: List[Tuple[PackPin, str]] = []
        for pin in self.source.pinned():
            if pin.kind not in self.KINDS:
                continue
            versions = await self.source.repository.versions(pin.source, self.root)
            if versions and versions[0] != pin.version:
                wanted.append((pin, versions[0]))
        self.logger.debug("%d packs have another version.", len(wanted))
        return self._merged(await self._planned(wanted))

    async def plan_rollback(self, name: str) -> WorkflowUpdatePlan:
        """Fetch the previous version of one pinned pack.

        Args:
            name (str): The name of the pack.

        Returns:
            WorkflowUpdatePlan: The change offered, or the pack refused.

        Raises:
            SEWorkflowNotPinned: If no workflow pack or catalogue of that name is pinned.
            SEWorkflowAmbiguousPack: If both a workflow pack and a catalogue have that name.
            SEWorkflowNoPrevious: If the pin has no previous version.
        """
        wanted = self._rollback_pin(name)
        self.logger.debug("Planning a rollback.")
        return await self._planned([wanted])

    async def update(self, rollback: Optional[str] = None) -> ExitCode:
        """Preview an update or a rollback, then write it once the person approved it.

        Args:
            rollback (Optional[str]): The pack to take back to its previous version, ``None`` to update all.

        Returns:
            ExitCode: ``FAILURE`` with no terminal and no ``--yes``, or with an overlap nobody can answer, otherwise
                ``SUCCESS``.
        """
        plan = await self.plan() if rollback is None else await self.plan_rollback(rollback)
        try:
            self.view.display(plan)
            if plan.idle or self.dry_run:
                self.logger.info("Nothing to write for %s.", self.COMMAND)
                return ExitCode.SUCCESS
            if not plan.overlaps or self._answerable():
                code = self.approval.settle(self.approval.confirm(self.QUESTION), self.COMMAND)
                if code is not None:
                    return code
            extensions = self.settle(plan)
            if extensions is None:
                self.console.line(LineKind.WARNING, self.OVERLAPS_WAIT.format(command=self.COMMAND))
                return ExitCode.FAILURE
            for pin in self.apply(plan, extensions):
                self.console.line(LineKind.DONE, f"Updated {pin.kind.value} {pin.name} to {pin.version}.")
            self.logger.info("Finished %s.", self.COMMAND)
            return ExitCode.SUCCESS
        finally:
            self.discard(plan)
