from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple, Union

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.registry.source.exception import (
    SEPackSourceEngineRangeError,
    SEPackSourceNotNeutralError,
    SEPackSourceSignatureError,
)
from hscaffold.extension.registry.source.source import PackSource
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
)
from hscaffold.module.lifecycle.workflow.preview.preview import WorkflowUpdatePreview
from hscaffold.module.lifecycle.workflow.snapshot.snapshot import PackSnapshot


class WorkflowUpdate:
    """Preview, confirm, pin and roll back the workflow packs and model catalogues (UC-F3-08, D43).

    Attributes:
        COMMAND (ClassVar[str]): The command named when there is no terminal to confirm.
        QUESTION (ClassVar[str]): The question asked before anything is written.
        KINDS (ClassVar[Tuple[PackKind, ...]]): The kinds of pack the command updates.
        root (Path): The project root.
        engine_version (Optional[str]): The engine's version, ``None`` to read the installed one.
        dry_run (bool): Whether to stop after the preview.
        assume_yes (bool): Whether ``--yes`` was given.
        console (TerminalConsole): The console everything is printed through.
        source (PackSource): What fetches, verifies and pins the packs.
        difference (PackDifference): What tells what an offered pack changes.
        snapshot (PackSnapshot): What puts the lock and the store back when a write fails.
        view (WorkflowUpdatePreview): What prints the preview.
        approval (WriteApproval): What asks the person before a write.
        logger (Logger): The logger of the class.

    Notes:
        - It never writes ``harness.yaml`` and never reinstalls the engine.
        - **The source of a pack is never logged.**
    """

    COMMAND: ClassVar[str] = "workflow update"
    QUESTION: ClassVar[str] = "Write the new pins to the lock?"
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

    def apply(self, plan: WorkflowUpdatePlan) -> List[PackPin]:
        """Install every change of a plan as one write.

        Args:
            plan (WorkflowUpdatePlan): The plan the person approved.

        Returns:
            List[PackPin]: The pins installed.

        Raises:
            SEException: The error of an install, once the lock and the store are back.
            OSError: The error of an install, once the lock and the store are back.
        """
        pins: List[PackPin] = []
        try:
            self.snapshot.take([change.current for change in plan.changes])
            try:
                for change in plan.changes:
                    pins.append(self.source.install(change.preview, change.preview.pin.name))
            except (SEException, OSError) as error:
                self.logger.error("The update failed with %s, so the packs are put back.", type(error).__name__)
                self.snapshot.restore()
                raise
        finally:
            self.snapshot.discard()
        self.logger.info("Installed %d packs.", len(pins))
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

    async def plan(self) -> WorkflowUpdatePlan:
        """Fetch the newest version of each pinned workflow pack and catalogue that has another one.

        Returns:
            WorkflowUpdatePlan: The changes offered and the packs refused.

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
        return await self._planned(wanted)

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
            ExitCode: ``FAILURE`` with no terminal and no ``--yes``, otherwise ``SUCCESS``.
        """
        plan = await self.plan() if rollback is None else await self.plan_rollback(rollback)
        try:
            self.view.display(plan)
            if plan.idle or self.dry_run:
                self.logger.info("Nothing to write for %s.", self.COMMAND)
                return ExitCode.SUCCESS
            code = self.approval.settle(self.approval.confirm(self.QUESTION), self.COMMAND)
            if code is not None:
                return code
            for pin in self.apply(plan):
                self.console.line(LineKind.DONE, f"Updated {pin.kind.value} {pin.name} to {pin.version}.")
            self.logger.info("Finished %s.", self.COMMAND)
            return ExitCode.SUCCESS
        finally:
            self.discard(plan)
