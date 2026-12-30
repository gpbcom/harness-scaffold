from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.preview import PackPreview
from hscaffold.model.module.rule.enums import RuleSeverity
from hscaffold.model.module.rule.pack.backlog.backlog import RuleBacklog
from hscaffold.model.module.rule.pack.pack import RulePack
from hscaffold.model.module.rule.pack.rule.rule import RulePackRule
from hscaffold.module.rule.flow import RulesFlow
from hscaffold.module.rule.pack.content.content import RulePackContent
from hscaffold.module.rule.pack.exception import (
    SERulePackAlreadyAddedError,
    SERulePackRuleTakenError,
    SERulePackUnknownError,
    SERulePackUnprovedError,
)
from hscaffold.module.rule.pack.file.file import RulePackFiles


class RulePackInstall(RulesFlow):
    """Add a rule pack to a project, or update one already added, after the person approved what it brings.

    Attributes:
        ADD_COMMAND (ClassVar[str]): The name of the add command.
        UPDATE_COMMAND (ClassVar[str]): The name of the update command.
        YES_OPTION (ClassVar[str]): The option that approves without a question.
        QUESTION (ClassVar[str]): The question asked once, before anything is written.
        root (Path): The project root.
        console (TerminalConsole): The console everything is printed through.
        source (PackSource): Fetches, checks, stores and pins the pack.
        content (RulePackContent): Reads, relocates and proves the rules of the pack.
        files (RulePackFiles): The files a pack writes and takes away.
        logger (Logger): The logger of the flow.

    Notes:
        - **No enforcer of an unsigned pack runs before the person has typed the pack's name**, ``--yes`` or not.
        - **Nothing is written before the approval**: the preview is computed in memory.
        - Any failure after the first write gives back every file, and the checkout is removed on every path.
        - **The source is never logged**, since it may be private.
        - **The source, the licence and a licence change are shown before the question**, so they are approved with
          the rules.
        - No rule of the project changes its severity, and no language pack rule is touched.
    """

    ADD_COMMAND: ClassVar[str] = "rule pack add"
    UPDATE_COMMAND: ClassVar[str] = "rule pack update"
    YES_OPTION: ClassVar[str] = "--yes"
    QUESTION: ClassVar[str] = "Write these rules in the project?"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        source: Optional[PackSource] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            source (Optional[PackSource]): The pack source, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.logger = logger if logger else getLogger(__name__)
        self.source = source if source else PackSource(root)
        self.content = RulePackContent()
        self.files = RulePackFiles(root)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse_known(self, config: HarnessConfig, settings: RulesConfig, name: str) -> None:
        """Refuse a name the project already holds as a pack or as a language.

        Args:
            config (HarnessConfig): The configuration of the project.
            settings (RulesConfig): The rules settings.
            name (str): The name of the pack.

        Raises:
            SERulePackAlreadyAddedError: If a pack or a language has that name.
        """
        if settings.pack(name) is not None or any(language.id == name for language in config.languages):
            self.logger.error("The project already holds a pack of the name asked.")
            raise SERulePackAlreadyAddedError(
                f"The project already holds a pack or a language named {name}.",
                "Update the pack, or choose another one.",
            )
        self.logger.debug("The name %s is free.", name)

    def _trusted_name(self, pin: PackPin) -> Optional[str]:
        """Ask the person to type the name of an unsigned pack.

        Args:
            pin (PackPin): The pin of the pack.

        Returns:
            Optional[str]: The name to trust, or ``None`` when the person did not type the name of the pack.
        """
        if pin.signed:
            return pin.name
        typed = self.console.read(f"The pack {pin.name} is unsigned. Type its name to trust it:")
        if typed != pin.name:
            self.console.line(LineKind.REFUSED, f"The name was not typed. The unsigned pack {pin.name} is not added.")
            self.logger.warning("The name of an unsigned pack was not typed.")
            return None
        self.logger.info("The person typed the name of the unsigned pack %s.", pin.name)
        return typed

    def _project_ids(self, settings: RulesConfig) -> Set[str]:
        """List the rule IDs the project holds, in its index and among its pages.

        Args:
            settings (RulesConfig): The rules settings.

        Returns:
            Set[str]: The IDs.
        """
        entries = self.files.index.entries(self.project_path(settings.index_path))
        found = {entry.id for entry in entries}
        found.update(self.files.pages.ids(self.project_path(settings.pages_dir)))
        self.logger.debug("The project holds %d rule IDs.", len(found))
        return found

    def _check_taken(self, settings: RulesConfig, rules: Sequence[RulePackRule], owned: Set[str]) -> None:
        """Refuse a rule whose ID the project already holds, unless the pack owns it.

        Args:
            settings (RulesConfig): The rules settings.
            rules (Sequence[RulePackRule]): The rules of the pack.
            owned (Set[str]): The IDs the pack wrote or turned off before.

        Raises:
            SERulePackRuleTakenError: If a rule has the ID of a rule of the project.
        """
        taken = sorted(rule.id for rule in rules if rule.id in self._project_ids(settings) and rule.id not in owned)
        if taken:
            self.logger.error("%d rules of the pack have an ID the project holds.", len(taken))
            raise SERulePackRuleTakenError(
                f"The project already has the rules {', '.join(taken)}.",
                "Remove or renumber them, then add the pack again.",
            )

    def _existing_severity(self, settings: RulesConfig, rule_id: str) -> Optional[RuleSeverity]:
        """Read the severity of a rule already in the project.

        Args:
            settings (RulesConfig): The rules settings.
            rule_id (str): The rule.

        Returns:
            Optional[RuleSeverity]: Its severity, ``None`` when its rule file is absent.
        """
        path = self.files.pages.definition_path(self.project_path(settings.pages_dir), rule_id)
        definition = self.files.pages.read_definition(path)
        self.logger.debug("The rule %s has a rule file: %s.", rule_id, definition is not None)
        return definition.severity if definition is not None else None

    def _index_bytes(self, settings: RulesConfig, dropped: Sequence[str], rules: Sequence[RulePackRule]) -> int:
        """Count the UTF-8 bytes the change adds to the index, in memory.

        Args:
            settings (RulesConfig): The rules settings.
            dropped (Sequence[str]): The rules that leave.
            rules (Sequence[RulePackRule]): The rules written, in order.

        Returns:
            int: The bytes added, negative when the index shrinks.
        """
        index = self.files.index
        path = self.project_path(settings.index_path)
        before = self.files.text.read(path) if path.is_file() else ""
        text = before
        for rule_id in dropped:
            text = index.without(text, rule_id, str(path))
        for rule in rules:
            text = index.without(text, rule.id, str(path))
            if not text:
                text = index.HEADER + "\n"
            elif not text.endswith("\n"):
                text += "\n"
            link = index.link(path, self.files.pages.page_path(self.project_path(settings.pages_dir), rule.id))
            text += index.render_entry(rule.entry, link)
        added = len(text.encode("utf-8")) - len(before.encode("utf-8"))
        self.logger.debug("The index grows by %d bytes.", added)
        return added

    def _show(
        self,
        preview: PackPreview,
        rules: Sequence[RulePackRule],
        backlogs: Dict[str, int],
        added: int,
    ) -> None:
        """Print the preview of the change.

        Args:
            preview (PackPreview): The preview of the pack.
            rules (Sequence[RulePackRule]): The located rules, with their final severity.
            backlogs (Dict[str, int]): The number of backlog files of each rule.
            added (int): The UTF-8 bytes added to the index.
        """
        pin = preview.pin
        self.console.line(LineKind.INFORMATION, f"Pack {pin.name} {pin.version}, signature {pin.signature}.")
        for term in preview.terms():
            self.console.line(LineKind.INFORMATION, term)
        for rule in rules:
            kinds = ",".join(sorted({enforcer.kind.value for enforcer in rule.definition.enforcers}))
            severity = rule.definition.severity.value
            self.console.line(
                LineKind.INFORMATION,
                f"{rule.id}  {rule.entry.title}  {kinds}  {severity}  {backlogs.get(rule.id, 0)}",
            )
        self.console.line(LineKind.INFORMATION, f"Bytes added to the index: {added}")
        self.logger.debug("Showed the preview of %d rules.", len(rules))

    def _approved(self, assume_yes: bool) -> Optional[ExitCode]:
        """Ask once whether to write, unless ``--yes`` answered.

        Args:
            assume_yes (bool): Whether the change is approved without a question.

        Returns:
            Optional[ExitCode]: ``None`` to go on, or the exit code that ends the flow.
        """
        if assume_yes:
            return None
        answer = ConfirmPrompt(self.console, self.QUESTION, self.YES_OPTION, default=False).ask()
        match answer:
            case ConfirmAnswer.YES:
                return None
            case ConfirmAnswer.NO:
                self.console.line(LineKind.INFORMATION, "Nothing written.")
                self.logger.info("The person declined the change.")
                return ExitCode.SUCCESS
            case ConfirmAnswer.UNATTENDED:
                self.console.line(LineKind.REFUSED, f"Nothing written. Pass {self.YES_OPTION} to write without asking.")
                self.logger.warning("No terminal to ask, and %s was not given.", self.YES_OPTION)
                return ExitCode.FAILURE

    def _recorded(self, settings: RulesConfig, pack: RulePack) -> List[RulePack]:
        """Give the packs of the project with one added or replaced.

        Args:
            settings (RulesConfig): The rules settings.
            pack (RulePack): The pack to record.

        Returns:
            List[RulePack]: The other packs, then this one.
        """
        others = [item for item in (settings.packs or []) if item.name != pack.name]
        self.logger.debug("Recording %d packs.", len(others) + 1)
        return [*others, pack]

    def _apply(
        self,
        settings: RulesConfig,
        preview: PackPreview,
        trusted: str,
        payload: Sequence[str],
        written: Tuple[List[RulePackRule], List[RuleBacklog], List[str]],
        pack: RulePack,
    ) -> None:
        """Write the files, record the pack and install it, giving every file back on a failure.

        Args:
            settings (RulesConfig): The rules settings.
            preview (PackPreview): The preview of the pack.
            trusted (str): The name the person confirmed.
            payload (Sequence[str]): The files the project receives.
            written (Tuple[List[RulePackRule], List[RuleBacklog], List[str]]): The rules to write, their backlogs
                and the rules that leave.
            pack (RulePack): The pack to record.

        Raises:
            SEException: The error of a step, once the files are back.
            OSError: The error of a step, once the files are back.
        """
        rules, backlogs, dropped = written
        name = preview.pin.name
        paths = self.files.paths(settings, name, [*(rule.id for rule in rules), *dropped])
        saved = self.files.saved(paths)
        try:
            if dropped:
                self.files.remove(settings, name, dropped)
            self.files.write(settings, name, preview.checkout, payload, rules, backlogs)
            self.files.record(self._recorded(settings, pack))
            self.source.install(preview, trusted)
        except (SEException, OSError) as error:
            self.logger.error("The change failed with %s, so the files are given back.", type(error).__name__)
            self.files.restore(settings, name, saved)
            raise
        self.logger.info("Wrote %d rules of the pack %s.", len(rules), name)

    def _same_pack(self, preview: PackPreview, current: Optional[RulePack]) -> Optional[ExitCode]:
        """Check an update against the pack recorded.

        Args:
            preview (PackPreview): The preview of the pack at its new version.
            current (Optional[RulePack]): The pack recorded, ``None`` for an addition.

        Returns:
            Optional[ExitCode]: ``SUCCESS`` when the version is already pinned, else ``None``.

        Raises:
            SERulePackUnknownError: If the source now holds a pack of another name.
        """
        if current is None:
            return None
        if preview.pin.name != current.name:
            self.logger.error("The source of the pack %s holds another pack now.", current.name)
            raise SERulePackUnknownError(
                f"The source of {current.name} now holds a pack named {preview.pin.name}.",
                "Add that pack by its own name.",
            )
        if preview.pin.version == current.version:
            self.console.line(LineKind.INFORMATION, f"The pack {current.name} is already at {current.version}.")
            self.logger.info("The pack %s is already at the version asked.", current.name)
            return ExitCode.SUCCESS
        return None

    async def _located(
        self,
        config: HarnessConfig,
        settings: RulesConfig,
        preview: PackPreview,
        rules: Sequence[RulePackRule],
        payload: Sequence[str],
        current: Optional[RulePack],
    ) -> Tuple[List[RulePackRule], List[RuleBacklog]]:
        """Prove the rules in the checkout and give them their severity and backlog.

        Args:
            config (HarnessConfig): The configuration of the project.
            settings (RulesConfig): The rules settings.
            preview (PackPreview): The preview of the pack.
            rules (Sequence[RulePackRule]): The rules to write.
            payload (Sequence[str]): The files the project receives.
            current (Optional[RulePack]): The pack recorded, ``None`` for an addition.

        Returns:
            Tuple[List[RulePackRule], List[RuleBacklog]]: The rules located in the pack's folder, and the
                backlogs of the new rules.

        Raises:
            SERulePackUnprovedError: If a rule does not prove itself on its examples.
        """
        prefix = preview.checkout.relative_to(self.root).as_posix()
        folder = self.files.folder(settings, preview.pin.name)
        proof = [self.content.located(rule, payload, prefix) for rule in rules]
        findings = await self.content.unproved(self.root, proof)
        if findings:
            named = sorted({finding.rule_id for finding in findings if finding.rule_id})
            self.logger.error("%d rules of the pack do not prove themselves.", len(named))
            raise SERulePackUnprovedError(
                f"These rules do not prove themselves on their examples: {', '.join(named)}.",
                "Fix their examples or their enforcers in the pack.",
            )
        owned = set(current.rules) if current else set()
        project_files = await self.files.backlogs.project_files(config)
        final: List[RulePackRule] = []
        backlogs: List[RuleBacklog] = []
        for rule in rules:
            severity = self._existing_severity(settings, rule.id) if rule.id in owned else None
            if severity is None:
                scoped = self.files.backlogs.in_scope(config, rule.definition.scope, project_files)
                severity = settings.starting_severity if scoped else RuleSeverity.ERROR
                located = self.content.located(rule, payload, prefix, severity)
                broken = await self.files.backlogs.breaking(located.definition, scoped)
                if broken or (scoped and severity == RuleSeverity.WARNING):
                    backlogs.append(RuleBacklog(rule=rule.id, files=broken))
            final.append(self.content.located(rule, payload, folder, severity))
        self.logger.debug("Located %d rules and %d backlogs.", len(final), len(backlogs))
        return final, backlogs

    async def _steps(
        self,
        config: HarnessConfig,
        settings: RulesConfig,
        preview: PackPreview,
        current: Optional[RulePack],
        assume_yes: bool,
    ) -> ExitCode:
        """Run the steps shared by an addition and an update.

        Args:
            config (HarnessConfig): The configuration of the project.
            settings (RulesConfig): The rules settings.
            preview (PackPreview): The preview of the pack.
            current (Optional[RulePack]): The pack recorded, ``None`` for an addition.
            assume_yes (bool): Whether the change is approved without a question.

        Returns:
            ExitCode: The exit code of the command.
        """
        pin = preview.pin
        self.logger.debug("Started the steps for the pack %s, an update: %s.", pin.name, current is not None)
        if current is None:
            self._refuse_known(config, settings, pin.name)
        same = self._same_pack(preview, current)
        if same is not None:
            return same
        trusted = self._trusted_name(pin)
        if trusted is None:
            return ExitCode.FAILURE
        payload = self.content.payload(preview.files)
        every = self.content.read(preview.checkout, preview.files)
        off = [item for item in (current.off if current else []) if item.rule in {rule.id for rule in every}]
        owned = {*current.rules, *(item.rule for item in current.off)} if current else set()
        self._check_taken(settings, every, owned)
        rules = [rule for rule in every if rule.id not in {item.rule for item in off}]
        final, backlogs = await self._located(config, settings, preview, rules, payload, current)
        dropped = sorted(set(current.rules) - {rule.id for rule in rules}) if current else []
        added = self._index_bytes(settings, dropped, final)
        counts = {backlog.rule: len(backlog.files) for backlog in backlogs}
        for rule in final:
            if rule.id not in counts and current is not None and rule.id in current.rules:
                kept = self.files.backlogs.read(settings, rule.id)
                counts[rule.id] = len(kept.files) if kept is not None else 0
        self._show(preview, final, counts, added)
        stop = self._approved(assume_yes)
        if stop is not None:
            return stop
        pack = RulePack(
            name=pin.name,
            version=pin.version,
            source=pin.source,
            signature=pin.signature,
            rules=[rule.id for rule in final],
            off=list(off),
        )
        self._apply(settings, preview, trusted, payload, (final, backlogs, dropped), pack)
        self.console.line(LineKind.DONE, f"Wrote {len(final)} rules of the pack {pin.name} {pin.version}.")
        self.console.line(LineKind.NEXT_STEP, "Run hscaffold upgrade to render the rules for each AI tool.")
        return ExitCode.SUCCESS

    async def _run(
        self,
        config: HarnessConfig,
        settings: RulesConfig,
        preview: PackPreview,
        current: Optional[RulePack],
        assume_yes: bool,
    ) -> ExitCode:
        """Run the steps, then remove the checkout when the installation did not.

        Args:
            config (HarnessConfig): The configuration of the project.
            settings (RulesConfig): The rules settings.
            preview (PackPreview): The preview of the pack.
            current (Optional[RulePack]): The pack recorded, ``None`` for an addition.
            assume_yes (bool): Whether the change is approved without a question.

        Returns:
            ExitCode: The exit code of the command.
        """
        try:
            return await self._steps(config, settings, preview, current, assume_yes)
        finally:
            if preview.checkout.exists():
                self.source.discard(preview)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def add(self, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode:
        """Add a rule pack to the project.

        Args:
            source (str): The Git source of the pack, or its name in an index of ``packs.index``.
            version (Optional[str]): The tag to add, the newest one that fits the engine when ``None``.
            assume_yes (bool): Whether to write without asking, the name of an unsigned pack still being typed.

        Returns:
            ExitCode: ``SUCCESS`` when the pack was added or the person declined, ``FAILURE`` when nothing was
                written for want of an answer.

        Notes:
            - The errors of the pack source, such as a name no index holds, a withdrawn or an unsigned index
              entry, propagate and nothing is written.
        """
        config = self.harness()
        settings = self.settings(config)
        self.logger.debug("Adding a rule pack, version given: %s.", version is not None)
        indexes = config.packs.index if config.packs else []
        preview = await self.source.preview(PackKind.RULE, source, version, indexes)
        return await self._run(config, settings, preview, None, assume_yes)

    async def update(self, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode:
        """Update a rule pack of the project from its recorded source.

        Args:
            name (str): The name of the pack.
            version (Optional[str]): The tag to update to, the newest one that fits the engine when ``None``.
            assume_yes (bool): Whether to write without asking, the name of an unsigned pack still being typed.

        Returns:
            ExitCode: ``SUCCESS`` when the pack was updated, was already at the version or the person declined,
                ``FAILURE`` when nothing was written for want of an answer.

        Raises:
            SERulePackUnknownError: If no pack of that name was added, or it is a language's.
        """
        config = self.harness()
        settings = self.settings(config)
        current = settings.pack(name)
        if current is None or current.source == RulePack.REGISTRY:
            self.logger.error("No pack of the name asked was added.")
            raise SERulePackUnknownError(
                f"No rule pack named {name} was added to the project.",
                "Name a pack of rules.packs in harness.yaml that comes from a Git source.",
            )
        preview = await self.source.preview(PackKind.RULE, current.source, version)
        return await self._run(config, settings, preview, current, assume_yes)
