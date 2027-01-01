"""The check that a workflow pack or an agent pack is provider-neutral."""

from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Set

# Third-party imports
import yaml

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigUnreadable
from hscaffold.engine.orchestrator.pack.check.exception import SEWorkflowPackCheckNotNeutral
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackMissing, SEWorkflowPackUnreadable
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.extension.catalog.exception import SECatalogError
from hscaffold.extension.catalog.provider.provider import ProviderCatalogFile
from hscaffold.extension.registry.source.exception import SEPackSourceReadError
from hscaffold.extension.registry.source.manifest.manifest import PackManifestFile
from hscaffold.model.engine.orchestrator.pack.finding.finding import PackWordFinding
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier


class WorkflowPackCheck:
    """The check that a workflow or agent pack names no provider, AI coding tool or model (BR-F5-13, REQ-T05-09).

    Attributes:
        NOT_NEUTRAL_ACTION (ClassVar[str]): The action of the refusal of a pack that is not neutral.
        PLACEHOLDER_MODEL (ClassVar[str]): The model name a catalogue writes when its tool picks the model itself.
        packs (WorkflowPackFile): The reader of the workflow packs.
        manifests (PackManifestFile): The reader of the vendor words.
        catalogs(ProviderCatalogFile): The reader of the model catalogues.
        logger (Logger): The logger of the check.

    Notes:
        - A word matches as a whole word, case-insensitively: it is bounded by characters that are no letter and no
          digit, as ``PackManifestFile.ensure_neutral`` matches.
        - ``PLACEHOLDER_MODEL`` names no model, and it is an ordinary word and the name of a shipped pack.
        - **No content of a pack is ever logged**, only names, lines and type names.
    """

    NOT_NEUTRAL_ACTION: ClassVar[str] = "Name a tier, a reasoning level or a neutral tool name instead."
    PLACEHOLDER_MODEL: ClassVar[str] = "default"

    def __init__(
        self,
        packs: Optional[WorkflowPackFile] = None,
        manifests: Optional[PackManifestFile] = None,
        catalogs: Optional[ProviderCatalogFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            packs (Optional[WorkflowPackFile]): The reader of the packs, the shipped packs by default.
            manifests (Optional[PackManifestFile]): The reader of the vendor words, those of ``app.yaml`` by default.
            catalogs(Optional[ProviderCatalogFile]): The reader of the model catalogues, those of ``app.yaml`` by
                default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.packs = packs if packs else WorkflowPackFile()
        self.manifests = manifests if manifests else PackManifestFile()
        self.catalogs = catalogs if catalogs else ProviderCatalogFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def words(self) -> List[str]:
        """Give the words a pack may not hold.

        Returns:
            List[str]: The vendor words, the providers and the model names of their catalogues, in lower case, each
            once, sorted.

        Raises:
            SEWorkflowPackUnreadable: If the vendor catalogue or a provider catalogue cannot be read.
        """
        try:
            found: Set[str] = set(self.manifests.words())
            for provider in self.catalogs.providers():
                catalog = self.catalogs.read(provider)
                found.add(provider)
                found.update(model.name for model in catalog.models)
                found.update(catalog.tiers.model_for(tier) for tier in AgentTier)
        except (SEPackSourceReadError, SECatalogError) as error:
            self.logger.error("Cannot read the words a pack may not hold: %s.", type(error).__name__)
            raise SEWorkflowPackUnreadable(
                f"Cannot read the words a pack may not hold: {error.cause}", error.action
            ) from error
        words = sorted({word.lower() for word in found} - {self.PLACEHOLDER_MODEL})
        self.logger.debug("A pack may not hold %d words.", len(words))
        return words

    def findings(self, name: str, text: str) -> List[PackWordFinding]:
        """Find every word of a provider, an AI coding tool or a model in a text.

        Args:
            name (str): The name of the pack the text is of.
            text (str): The text to search.

        Returns:
            List[PackWordFinding]: The occurrences, sorted by line then column, empty for a neutral text.

        Raises:
            SEWorkflowPackUnreadable: If the words cannot be read.
        """
        words = sorted(self.words(), key=lambda word: (-len(word), word))
        if not words:
            self.logger.debug("There is no word to look for in %s.", name)
            return []
        alternatives = "|".join(re.escape(word) for word in words)
        pattern = re.compile(rf"(?<![^\W_])(?:{alternatives})(?![^\W_])", re.IGNORECASE)
        findings = [
            PackWordFinding(pack=name, line=number, word=match.group(0))
            for number, line in enumerate(text.split("\n"), start=1)
            for match in pattern.finditer(line)
        ]
        self.logger.debug("Found %d vendor words in %s.", len(findings), name)
        return findings

    def ensure_text(self, name: str, text: str) -> None:
        """Refuse a text that names a provider, an AI coding tool or a model.

        Args:
            name (str): The name of the pack the text is of.
            text (str): The text to check.

        Raises:
            SEWorkflowPackCheckNotNeutral: At the first word found, giving the pack, the line and the word.
            SEWorkflowPackUnreadable: If the words cannot be read.
        """
        findings = self.findings(name, text)
        if findings:
            first = findings[0]
            self.logger.error("The workflow pack %s names a vendor word on line %d.", name, first.line)
            raise SEWorkflowPackCheckNotNeutral(
                f"Workflow pack {name} names {first.word} on line {first.line}.", self.NOT_NEUTRAL_ACTION
            )
        self.logger.debug("The workflow pack %s is neutral.", name)

    def text_of(self, name: str) -> str:
        """Give the text of a pack: its file, or the YAML of its entry of ``app.yaml``.

        Args:
            name (str): The name of the pack.

        Returns:
            str: The text of the pack.

        Raises:
            SEWorkflowPackMissing: If there is no such file or entry.
            SEWorkflowPackUnreadable: If it cannot be read or is not UTF-8.
        """
        path = self.packs.path(name)
        self.logger.debug("Reading the text of the pack %s from %s.", name, path)
        try:
            if self.packs.folder is None:
                entry = self.packs.app_config.find(self.packs.SECTION, name)
                text = None if entry is None else yaml.safe_dump(entry, sort_keys=False, allow_unicode=True)
            else:
                text = path.read_text(encoding="utf-8") if path.exists() else None
        except (SEAppConfigUnreadable, OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEWorkflowPackUnreadable(
                f"Cannot read {path}.",
                "Check that it is a YAML file in UTF-8 that you may read.",
            ) from error
        if text is None:
            self.logger.error("No workflow pack %s in %s.", name, path)
            raise SEWorkflowPackMissing(
                f"There is no workflow pack {name} in {path}.",
                "Ask for a pack that exists, or add it.",
            )
        return text

    def check(self, name: str) -> WorkflowPack:
        """Read one pack and refuse it if it is not neutral.

        Args:
            name (str): The name of the pack.

        Returns:
            WorkflowPack: The checked pack.

        Raises:
            SEWorkflowPackMissing: If there is no such file or entry.
            SEWorkflowPackUnreadable: If the pack or the words cannot be read.
            SEWorkflowPackStepKindUnknown: If a step names a kind the engine does not know.
            SEWorkflowPackInvalid: If the data does not validate or names another pack.
            SEWorkflowPackEngineExcluded: If the pack does not run on this engine.
            SEWorkflowPackCheckNotNeutral: If the pack names a provider, an AI coding tool or a model.
        """
        pack = self.packs.read(name)
        self.ensure_text(name, self.text_of(name))
        self.logger.info("Checked the workflow pack %s.", name)
        return pack

    def check_all(self) -> List[str]:
        """Check every pack available, stopping at the first refusal.

        Returns:
            List[str]: The names checked.

        Raises:
            SEWorkflowPackMissing: If a pack has no file or entry.
            SEWorkflowPackUnreadable: If the packs or the words cannot be read.
            SEWorkflowPackStepKindUnknown: If a step names a kind the engine does not know.
            SEWorkflowPackInvalid: If a pack does not validate or names another pack.
            SEWorkflowPackEngineExcluded: If a pack does not run on this engine.
            SEWorkflowPackCheckNotNeutral: If a pack names a provider, an AI coding tool or a model.
        """
        names = self.packs.names()
        for name in names:
            self.check(name)
        self.logger.info("Checked %d workflow packs.", len(names))
        return names
