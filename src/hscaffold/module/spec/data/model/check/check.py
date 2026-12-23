from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from operator import attrgetter
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.module.setup.generation.pack.exception import SEPackSetPackInvalid, SEPackSetPackUnknown
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.data.model.code.code import DataModelCode
from hscaffold.module.spec.data.model.table.table import EntityTable
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class DataModelCheck(SemanticCheck):
    """The check that asks where the entity pages disagree with each other or with the code's models.

    Attributes:
        NAME (ClassVar[ClarificationCheck]): The name of the check.
        ENTITY_KIND (ClassVar[str]): The kind code of the entity pages, the prefix ``E`` of ``E-F<n>-NN``.
        root (Path): The folder of the project, whose code is read.
        packs (Optional[Sequence[LanguagePack]]): The packs that read the code, those of the configuration when
            ``None``.
        pages (Optional[Sequence[str]]): The entity pages the findings are limited to, all of them when ``None``.
        table (EntityTable): The reader of the entity pages.
        logger (Logger): The logger of the check.

    Notes:
        - **It only asks: it never writes a page and never changes the exit code** (BR-F4-08).
        - A project with no entity page is not asked and its code is not scanned (D47).
        - It never raises.
    """

    NAME: ClassVar[ClarificationCheck] = ClarificationCheck.DATA_MODEL
    ENTITY_KIND: ClassVar[str] = "E"

    def __init__(
        self,
        root: Path,
        packs: Optional[Sequence[LanguagePack]] = None,
        pages: Optional[Sequence[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            root (Path): The folder of the project, whose code is read.
            packs (Optional[Sequence[LanguagePack]]): The packs that read the code, those of the configuration by
                default.
            pages (Optional[Sequence[str]]): The entity pages, relative to the specifications folder, the findings
                are limited to, all of them by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.root = root
        self.packs = packs
        self.pages = pages
        self.table = EntityTable()

    ############################
    # Internal Helpers Methods #
    ############################

    def _letters(self, text: str) -> str:
        """Reduce a name to its lower-case letters and digits.

        Args:
            text (str): The name.

        Returns:
            str: The letters and digits of the name, in lower case.

        Notes:
            - Runs for every event: ``questions`` logs the counts.
        """
        return re.sub(r"[^a-z0-9]", "", text.lower())

    def _wanted(self, relatives: Sequence[str]) -> bool:
        """Tell whether a finding about pages is kept.

        Args:
            relatives (Sequence[str]): The pages the finding is about.

        Returns:
            bool: ``True`` when no page limit is set or one of the pages is within it.

        Notes:
            - Runs for every event: ``questions`` logs the counts.
        """
        return self.pages is None or any(relative in self.pages for relative in relatives)

    def _conflicts(self, entities: List[SpecDocument]) -> List[ClarificationFinding]:
        """Find the fields that two entity pages give two types.

        Args:
            entities (List[SpecDocument]): The entity pages, sorted by path.

        Returns:
            List[ClarificationFinding]: One finding per name and type pair, on the field of the later page.
        """
        found: List[ClarificationFinding] = []
        firsts: Dict[str, Dict[str, Tuple[str, str]]] = {}
        done: Set[Tuple[str, str, str]] = set()
        for document in entities:
            for line, field in self.table.fields(document):
                name = field.name.lower()
                kind = field.type.lower()
                known = firsts.setdefault(name, {})
                for other, (page, written) in sorted(known.items()):
                    if page == document.relative or other == kind:
                        continue
                    low, high = sorted((other, kind))
                    pair = (name, low, high)
                    if pair in done:
                        continue
                    done.add(pair)
                    if not self._wanted([page, document.relative]):
                        continue
                    found.append(
                        self._clarification(
                            document,
                            line,
                            f"{document.relative} gives the field {field.name} the type {field.type}, "
                            f"but {page} gives it the type {written}.",
                            [
                                ClarificationOption(label=f"Use {written} as on {page}"),
                                ClarificationOption(label=f"Use {field.type} as on {document.relative}"),
                            ],
                        )
                    )
                known.setdefault(kind, (document.relative, field.type))
        self.logger.debug("Found %d fields with two types.", len(found))
        return found

    def _extras(self, entities: List[SpecDocument], config: HarnessConfig) -> List[ClarificationFinding]:
        """Find the fields of the code's models that their entity page does not list.

        Args:
            entities (List[SpecDocument]): The entity pages, sorted by path.
            config (HarnessConfig): The configuration of the project, for the packs.

        Returns:
            List[ClarificationFinding]: One finding per field, on the fields heading of the page.
        """
        packs = self._packs(config)
        if not packs:
            return []
        listed: List[Tuple[SpecDocument, str, Set[str]]] = []
        for document in entities:
            if self._wanted([document.relative]):
                names = {field.name.lower() for _, field in self.table.fields(document)}
                listed.append((document, self._letters(self.table.name(document)), names))
        found: List[ClarificationFinding] = []
        for model in DataModelCode(self.root).models(packs):
            code_name = self._letters(model.name)
            singular = code_name[:-1] if code_name.endswith("s") else code_name
            for document, page_name, names in listed:
                if not page_name or page_name not in (code_name, singular):
                    continue
                for field in model.fields:
                    if field.lower() in names:
                        continue
                    found.append(
                        self._clarification(
                            document,
                            self.table.heading_line(document),
                            f"{model.file} line {model.line} gives {model.name} the field {field}, "
                            f"which {document.relative} does not list.",
                            [
                                ClarificationOption(label=f"Add {field} to {document.relative}"),
                                ClarificationOption(label=f"Keep {document.relative} as it is and say why"),
                            ],
                        )
                    )
        self.logger.debug("Found %d fields of the code that a page lacks.", len(found))
        return found

    def _packs(self, config: HarnessConfig) -> Sequence[LanguagePack]:
        """Give the packs that read the code.

        Args:
            config (HarnessConfig): The configuration of the project.

        Returns:
            Sequence[LanguagePack]: The packs given, else those of the configuration, none when they cannot be built.
        """
        if self.packs is not None:
            return self.packs
        try:
            return PackSet().packs(config)
        except (SEPackSetPackInvalid, SEPackSetPackUnknown) as error:
            self.logger.warning("The language packs cannot be built: %s", type(error).__name__)
            self.notices.append("The code was not checked, as the language packs cannot be built.")
            return []

    ############################
    # Publicly Exposed Methods #
    ############################

    def entity_pages(self, tree: SpecTree) -> List[SpecDocument]:
        """List the entity pages of a tree.

        Args:
            tree (SpecTree): The parsed specifications, whose pages are added first.

        Returns:
            List[SpecDocument]: The pages of the entity kind, sorted by relative path.
        """
        for path in tree.paths():
            tree.add(path)
        found = []
        for document in tree.pages():
            kind = tree.kind_of(document)
            if kind is not None and kind.prefix == self.ENTITY_KIND:
                found.append(document)
        found.sort(key=attrgetter("relative"))
        self.logger.debug("Found %d entity pages.", len(found))
        return found

    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]:
        """Find where the data model pages disagree with each other or with the code.

        Args:
            tree (SpecTree): The parsed specifications.
            config (HarnessConfig): The configuration of the project, for the packs.

        Returns:
            List[ClarificationFinding]: The findings, none when the project has no entity page.
        """
        self.notices = []
        entities = self.entity_pages(tree)
        if not entities:
            self.logger.info("The specifications have no entity page, so the data model check is skipped.")
            return []
        found = self._conflicts(entities)
        found.extend(self._extras(entities, config))
        self.logger.info("The data model check found %d questions.", len(found))
        return found
