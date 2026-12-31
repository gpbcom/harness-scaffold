from __future__ import annotations

# Standard library imports
from hashlib import sha256
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackError
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.personal.method.method import PersonalMethod
from hscaffold.model.core.config.personal.variant.brief.brief import VariantBrief
from hscaffold.model.core.config.personal.variant.brief.exception import SEVariantBriefInvalidText
from hscaffold.model.core.config.personal.variant.enums import VariantPartKind
from hscaffold.model.core.config.personal.variant.part.part import VariantPart
from hscaffold.model.core.config.personal.variant.variant import PersonalVariant
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.module.rule.exception import SERuleDefinitionUnreadableError
from hscaffold.module.rule.index.page.page import RulePageFile
from hscaffold.module.ticket.plan.variant.eligibility.eligibility import PersonalVariantEligibility
from hscaffold.module.ticket.plan.variant.exception import SEPersonalVariantRefused, SEPersonalVariantUnreadable
from hscaffold.module.ticket.plan.variant.guard.guard import PersonalVariantGuard


class PersonalVariantResolver:
    """Resolve the personal variant of a person from their method settings and method folder (REQ-T01-14).

    Attributes:
        AGENTS_FOLDER (ClassVar[str]): The folder of the agent briefs, below the overrides folder.
        PACKS_FOLDER (ClassVar[str]): The folder of the personal workflow packs, below the overrides folder.
        HASH_PREFIX (ClassVar[str]): The prefix of a hash.
        HOME_MARK (ClassVar[str]): The first character of a path under the home folder.
        HIDDEN_MARK (ClassVar[str]): The first character of a name that is ignored.
        root (Path): The root of the project.
        settings (PersonalSettingsFile): The personal settings of the person at the machine.
        eligibility (PersonalVariantEligibility): Says which tickets the variant applies to.
        guard (PersonalVariantGuard): Refuses what a variant may not hold.
        home (Path): The home folder of the person.
        logger (Logger): The logger of the resolver.

    Notes:
        - The resolver writes nothing.
        - **No brief text and no home path is logged or put in a message of this class**, only relative paths, IDs
          and counts.
    """

    AGENTS_FOLDER: ClassVar[str] = "agents"
    PACKS_FOLDER: ClassVar[str] = "packs"
    HASH_PREFIX: ClassVar[str] = "sha256:"
    HOME_MARK: ClassVar[str] = "~"
    HIDDEN_MARK: ClassVar[str] = "."

    def __init__(
        self,
        root: Path,
        settings: Optional[PersonalSettingsFile] = None,
        eligibility: Optional[PersonalVariantEligibility] = None,
        guard: Optional[PersonalVariantGuard] = None,
        home: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the resolver of the variants of a project.

        Args:
            root (Path): The root of the project.
            settings (Optional[PersonalSettingsFile]): The personal settings, ``PersonalSettingsFile(home=home)`` by
                default.
            eligibility (Optional[PersonalVariantEligibility]): The eligibility, built on ``root`` and the settings by
                default.
            guard (Optional[PersonalVariantGuard]): The guard, ``PersonalVariantGuard()`` by default.
            home (Optional[Path]): The home folder, ``Path.home()`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.settings = settings if settings is not None else PersonalSettingsFile(home=home)
        self.eligibility = (
            eligibility if eligibility is not None else PersonalVariantEligibility(root, settings=self.settings)
        )
        self.guard = guard if guard is not None else PersonalVariantGuard()
        self.home = home if home is not None else Path.home()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _expand(self, value: str) -> Path:
        """Give the path of a setting, its leading ``~`` replaced by the home folder.

        Args:
            value (str): The path as written in the settings.

        Returns:
            Path: The expanded path.
        """
        if not value.startswith(self.HOME_MARK):
            return Path(value)
        self.logger.debug("Expanding a path of the home folder.")
        return self.home / value[len(self.HOME_MARK) :].lstrip("/\\")

    def _content(self, path: Path, name: str) -> Tuple[bytes, str]:
        """Read a file of a variant and hash its bytes.

        Args:
            path (Path): The file.
            name (str): The relative name of the file, used in the log and the message.

        Returns:
            Tuple[bytes, str]: The bytes and their hash.

        Raises:
            SEPersonalVariantUnreadable: If the file cannot be read.
        """
        try:
            content = path.read_bytes()
        except OSError as error:
            self.logger.error("Cannot read the personal file %s: %s.", name, type(error).__name__)
            raise SEPersonalVariantUnreadable(
                f"Cannot read the personal file '{name}'.",
                "Check that it is a file that you may read.",
            ) from error
        self.logger.debug("Read the personal file %s.", name)
        return content, f"{self.HASH_PREFIX}{sha256(content).hexdigest()}"

    def _override_files(self, folder: Path) -> List[Tuple[str, Path]]:
        """List the files of the overrides folder that are overrides.

        Args:
            folder (Path): The overrides folder.

        Returns:
            List[Tuple[str, Path]]: The relative path with ``/`` and the file, sorted by relative path. The
                ``packs/`` sub-tree and hidden names are left out.

        Raises:
            SEPersonalVariantUnreadable: If the overrides folder is not a folder.
        """
        if not folder.exists():
            self.logger.debug("The personal overrides folder does not exist.")
            return []
        if not folder.is_dir():
            self.logger.error("The personal overrides folder is not a folder.")
            raise SEPersonalVariantUnreadable(
                "The setting method.overrides-dir does not name a folder.",
                "Set it to a folder, or remove it.",
            )
        files: List[Tuple[str, Path]] = []
        for path in folder.rglob("*"):
            relative = path.relative_to(folder)
            hidden = any(part.startswith(self.HIDDEN_MARK) for part in relative.parts)
            packed = len(relative.parts) > 1 and relative.parts[0] == self.PACKS_FOLDER
            if path.is_file() and not hidden and not packed:
                files.append((relative.as_posix(), path))
        self.logger.debug("Found %d personal overrides.", len(files))
        return sorted(files)

    def _overrides(self, folder: Path) -> Tuple[List[VariantPart], List[VariantBrief]]:
        """Read the overrides of the folder.

        Args:
            folder (Path): The overrides folder.

        Returns:
            Tuple[List[VariantPart], List[VariantBrief]]: One part and one brief for each override.

        Raises:
            SEPersonalVariantInsideRepository: If a file is inside the repository.
            SEPersonalVariantRefused: If a file is not the addition to a brief, or is empty.
            SEPersonalVariantUnreadable: If a file cannot be read or is not UTF-8.
        """
        parts: List[VariantPart] = []
        briefs: List[VariantBrief] = []
        for relative, path in self._override_files(folder):
            self.guard.check_outside(path, self.root)
            kind = self.guard.check_override(relative)
            content, digest = self._content(path, relative)
            try:
                briefs.append(VariantBrief(kind=kind, text=content.decode("utf-8")))
            except UnicodeDecodeError as error:
                self.logger.error("The personal override %s is not UTF-8.", relative)
                raise SEPersonalVariantUnreadable(
                    f"The personal override '{relative}' is not UTF-8.",
                    "Save it in UTF-8.",
                ) from error
            except SEVariantBriefInvalidText as error:
                self.logger.error("The personal override %s is empty.", relative)
                raise SEPersonalVariantRefused(
                    f"The personal override '{relative}' is empty.",
                    "Write the addition to the brief, or remove the file.",
                ) from error
            parts.append(VariantPart(kind=VariantPartKind.OVERRIDE, name=relative, hash=digest))
        self.logger.debug("Read %d personal overrides.", len(parts))
        return parts, briefs

    def _workflow(self, method: PersonalMethod, name: str) -> Tuple[VariantPart, WorkflowPack]:
        """Read the workflow pack the person chose, their own file first.

        Args:
            method (PersonalMethod): The method settings.
            name (str): The name of the pack.

        Returns:
            Tuple[VariantPart, WorkflowPack]: The part of the pack and the pack. An installed pack has no hash.

        Raises:
            SEPersonalVariantInsideRepository: If the personal pack file is inside the repository.
            SEPersonalVariantRefused: If the pack is missing or refused.
            SEPersonalVariantUnreadable: If the personal pack file cannot be read.
        """
        packs = self.packs_folder(method)
        reader = WorkflowPackFile()
        digest: Optional[str] = None
        if packs is not None:
            personal = WorkflowPackFile(folder=packs)
            path = personal.path(name)
            if path.exists():
                self.guard.check_outside(path, self.root)
                digest = self._content(path, f"{self.PACKS_FOLDER}/{path.name}")[1]
                reader = personal
        try:
            pack = reader.read(name)
        except SEWorkflowPackError as error:
            self.logger.error("Refused the workflow pack %s: %s.", name, type(error).__name__)
            raise SEPersonalVariantRefused(
                f"The workflow pack '{name}' of method.workflow is missing or refused.",
                "Set method.workflow to a pack that exists and keeps every control of the person, or remove it.",
            ) from error
        self.logger.info("Resolved the workflow pack %s.", name)
        part = VariantPart(kind=VariantPartKind.WORKFLOW, name=pack.name, version=pack.version, hash=digest)
        return part, pack

    def _rules(self, config: HarnessConfig, method: PersonalMethod) -> List[VariantPart]:
        """Read the personal rule files.

        Args:
            config (HarnessConfig): The configuration of the project.
            method (PersonalMethod): The method settings.

        Returns:
            List[VariantPart]: One part for each rule file, in the order of the settings.

        Raises:
            SEPersonalVariantInsideRepository: If a rule file is inside the repository.
            SEPersonalVariantRefused: If a rule takes the ID of a rule of the project or of a rule pack.
            SEPersonalVariantUnreadable: If a rule file is missing or cannot be read.
        """
        parts: List[VariantPart] = []
        if not method.rules:
            self.logger.debug("No personal rule.")
            return parts
        taken = self.taken_rule_ids(config)
        pages = RulePageFile()
        for value in method.rules:
            path = self._expand(value)
            self.guard.check_outside(path, self.root)
            try:
                definition = pages.read_definition(path)
            except (SERuleDefinitionUnreadableError, OSError) as error:
                self.logger.error("Cannot read the personal rule file %s: %s.", path.name, type(error).__name__)
                raise SEPersonalVariantUnreadable(
                    f"Cannot read the personal rule file '{path.name}'.",
                    "Fix the rule file, or remove it from method.rules.",
                ) from error
            if definition is None:
                self.logger.error("The personal rule file %s does not exist.", path.name)
                raise SEPersonalVariantUnreadable(
                    f"The personal rule file '{path.name}' does not exist.",
                    "Add the rule file, or remove it from method.rules.",
                )
            self.guard.check_rule(definition, taken)
            digest = self._content(path, path.name)[1]
            parts.append(VariantPart(kind=VariantPartKind.RULE, name=definition.id, hash=digest))
        self.logger.debug("Read %d personal rules.", len(parts))
        return parts

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self, method: PersonalMethod) -> Optional[Path]:
        """Give the overrides folder of the method settings.

        Args:
            method (PersonalMethod): The method settings.

        Returns:
            Optional[Path]: The folder, a leading ``~`` replaced by the home folder, or ``None`` when unset.
        """
        if method.overrides_dir is None:
            self.logger.debug("No personal overrides folder is set.")
            return None
        return self._expand(method.overrides_dir)

    def packs_folder(self, method: PersonalMethod) -> Optional[Path]:
        """Give the folder of the personal workflow packs.

        Args:
            method (PersonalMethod): The method settings.

        Returns:
            Optional[Path]: The ``packs`` folder of the overrides folder, or ``None`` when that is unset.
        """
        folder = self.folder(method)
        if folder is None:
            self.logger.debug("No folder of personal workflow packs is set.")
            return None
        return folder / self.PACKS_FOLDER

    def taken_rule_ids(self, config: HarnessConfig) -> List[str]:
        """List the IDs a personal rule may not take.

        Args:
            config (HarnessConfig): The configuration of the project.

        Returns:
            List[str]: The IDs of the rule pages and of the rules of the rule packs, on or off, sorted, each once.
        """
        rules = config.rules or RulesConfig()
        taken = set(RulePageFile().ids(self.root / rules.pages_dir))
        for pack in rules.packs or []:
            taken.update(pack.rules)
            taken.update(off.rule for off in pack.off)
        self.logger.debug("%d rule IDs are taken.", len(taken))
        return sorted(taken)

    def read(self, config: HarnessConfig, method: PersonalMethod) -> Optional[PersonalVariant]:
        """Read the personal variant that the method settings describe.

        Args:
            config (HarnessConfig): The configuration of the project.
            method (PersonalMethod): The method settings.

        Returns:
            Optional[PersonalVariant]: The variant, its parts the workflow, the overrides then the rules, or ``None``
                when the method is empty or no part is found.

        Raises:
            SEPersonalVariantInsideRepository: If a file of the variant is inside the repository.
            SEPersonalVariantRefused: If a part would change what a variant may not change.
            SEPersonalVariantUnreadable: If a file of the variant cannot be read.
        """
        if method.empty:
            self.logger.debug("The person set nothing of the method.")
            return None
        folder = self.folder(method)
        overrides: List[VariantPart] = []
        briefs: List[VariantBrief] = []
        if folder is not None:
            self.guard.check_outside(folder, self.root)
            overrides, briefs = self._overrides(folder)
        parts: List[VariantPart] = []
        pack: Optional[WorkflowPack] = None
        if method.workflow is not None:
            workflow, pack = self._workflow(method, method.workflow)
            parts.append(workflow)
        parts.extend(overrides)
        parts.extend(self._rules(config, method))
        if not parts:
            self.logger.info("The personal method holds no part.")
            return None
        self.logger.info("Resolved a personal variant of %d parts.", len(parts))
        return PersonalVariant(parts=parts, briefs=briefs, pack=pack)

    def for_ticket(self, ticket_id: str, config: HarnessConfig) -> Optional[PersonalVariant]:
        """Give the personal variant of a ticket, only where it is eligible.

        Args:
            ticket_id (str): The roadmap id of the ticket.
            config (HarnessConfig): The configuration of the project.

        Returns:
            Optional[PersonalVariant]: The variant, or ``None`` when it does not apply or holds no part.

        Raises:
            SEClaimFileInvalid: If the claims file cannot be read or does not validate.
            SEPersonalSettingsUnreadable: If the personal settings cannot be read.
            SEPersonalSettingsInvalid: If the personal settings are refused.
            SEPersonalVariantInsideRepository: If a file of the variant is inside the repository.
            SEPersonalVariantRefused: If a part would change what a variant may not change.
            SEPersonalVariantUnreadable: If a file of the variant cannot be read.
        """
        reason = self.eligibility.reason(ticket_id)
        if reason is not None:
            self.logger.info("No personal variant for %s: %s", ticket_id, reason)
            return None
        return self.read(config, self.settings.read().method)
