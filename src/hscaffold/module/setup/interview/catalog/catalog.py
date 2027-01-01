from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.model.module.setup.interview.fragment.fragment import Fragment
from hscaffold.model.module.setup.interview.fragment.topic.topic import FragmentTopic
from hscaffold.model.module.setup.interview.topic.topic import Topic
from hscaffold.module.setup.interview.catalog.file import InterviewFile
from hscaffold.module.setup.interview.exception import (
    SEInterviewFileInvalid,
    SEInterviewFileMissing,
    SEInterviewFileUnreadable,
    SEInterviewFragmentRefused,
    SEInterviewVersionMismatch,
)


class CatalogFile(InterviewFile[Catalog]):
    """The question catalogue shipped with the tool, with the ``interview.yaml`` fragments of the chosen packs.

    Attributes:
        FUNCTIONAL_FILE (ClassVar[str]): The file of the functional part, in a folder on disk.
        TECHNICAL_FILE (ClassVar[str]): The file of the technical part, in a folder on disk.
        FRAGMENT_FILE (ClassVar[str]): The name of the fragment file in a pack's folder.
        CATALOG_SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the two parts.
        PACK_SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the shipped packs.
        folder (Optional[Path]): The folder of the two parts, or ``None`` for ``app.yaml``.
        packs_folder (Optional[Path]): The folder that holds one folder per pack, or ``None`` for ``app.yaml``.
        fragment_file (InterviewFile[Fragment]): The reader of a pack's fragment.
        config (AppConfigFile): The configuration file of the engine.
        logger (Logger): The logger of the file.

    Notes:
        - Without a ``folder`` the parts are read from ``interview-catalog`` of ``app.yaml``, and without a
          ``packs_folder`` a pack with no fragment file is read from ``pack.<pack>.interview`` of ``app.yaml``.
        - A fragment only adds options and questions, after the catalogue's own, and never removes anything.
        - **No value of the files is logged**, only packs, paths and IDs.
    """

    FUNCTIONAL_FILE: ClassVar[str] = "functional.yaml"
    TECHNICAL_FILE: ClassVar[str] = "technical.yaml"
    FRAGMENT_FILE: ClassVar[str] = "interview.yaml"
    CATALOG_SECTION: ClassVar[str] = "interview-catalog"
    PACK_SECTION: ClassVar[str] = "pack"

    def __init__(
        self,
        folder: Optional[Path] = None,
        packs_folder: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the catalogue.

        Args:
            folder (Optional[Path]): The folder of the two parts, ``app.yaml`` by default.
            packs_folder (Optional[Path]): The folder of the packs, ``app.yaml`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(Catalog)
        self.logger = logger if logger else getLogger(__name__)
        self.folder = folder
        self.packs_folder = packs_folder
        self.fragment_file = InterviewFile(Fragment)
        self.config = AppConfigFile()

    ############################
    # Internal Helpers Methods #
    ############################

    def _shipped(self, *keys: str) -> JsonValue:
        """Read a section of ``app.yaml``.

        Args:
            *keys (str): The keys of the section.

        Returns:
            JsonValue: The section.

        Raises:
            SEInterviewFileMissing: If the section does not exist.
            SEInterviewFileUnreadable: If ``app.yaml`` cannot be read or is not YAML.
        """
        try:
            return self.config.section(*keys)
        except SEAppConfigSectionMissing as error:
            self.logger.error("The section %s of %s is missing.", " / ".join(keys), self.config.path)
            raise SEInterviewFileMissing(
                f"The section {' / '.join(keys)} of {self.config.path} is missing.",
                "Restore the section in app.yaml.",
            ) from error
        except SEAppConfigUnreadable as error:
            self.logger.error("Cannot read %s: %s.", self.config.path, type(error).__name__)
            raise SEInterviewFileUnreadable(
                f"Cannot read {self.config.path}.",
                "Check that app.yaml is a YAML file in UTF-8 that you may read.",
            ) from error

    def _shipped_packs(self) -> Path:
        """Give the folder of the shipped packs, where none holds a fragment file any more.

        Returns:
            Path: The folder ``extension/pack`` beside the folder of ``app.yaml``.
        """
        return self.config.path.parent.parent / self.config.EXTENSION_FOLDER / self.PACK_SECTION

    def _shipped_fragment(self, pack: str, source: str) -> Fragment:
        """Read the fragment of a shipped pack from ``app.yaml``.

        Args:
            pack (str): The ID of the pack.
            source (str): The section, named in a refusal.

        Returns:
            Fragment: The validated fragment.

        Raises:
            SEInterviewFileInvalid: If the fragment does not validate.
        """
        data = self._shipped(self.PACK_SECTION, pack, "interview")
        try:
            return Fragment.model_validate(data)
        except SEInvalidModelException as error:
            self.logger.error("Refused %s: %s.", source, type(error).__name__)
            raise SEInterviewFileInvalid(f"{source}: {error.cause}", error.action) from error
        except ValidationError as error:
            self.logger.error("Invalid fragment in %s.", source)
            raise SEInterviewFileInvalid(
                f"Invalid fragment in {source}.",
                "Check the section against the schema of the fragment.",
            ) from error

    def _part(self, source: str, data: JsonValue) -> Dict[str, JsonValue]:
        """Check the shape of one part of the catalogue.

        Args:
            source (str): The file, or the section of ``app.yaml``, the part comes from.
            data (JsonValue): The part, parsed.

        Returns:
            Dict[str, JsonValue]: The mapping with a version and a list of topics.

        Raises:
            SEInterviewFileInvalid: If the part is not a mapping of a version and a list of topics.
        """
        if isinstance(data, dict) and "version" in data and isinstance(data.get("topics"), list):
            return data
        self.logger.error("The part %s is not a mapping of a version and topics.", source)
        raise SEInterviewFileInvalid(
            f"{source} is not a mapping of a version and a list of topics.",
            "Write the part as a mapping with the keys version and topics.",
        )

    def _disk_part(self, path: Path) -> Dict[str, JsonValue]:
        """Read one part of the catalogue from a file on disk.

        Args:
            path (Path): The file of the part.

        Returns:
            Dict[str, JsonValue]: The mapping with a version and a list of topics.
        """
        return self._part(str(path), self._parse(path, self._read(path)))

    def _refuse_fragment(self, pack: str, path: str, reason: str) -> SEInterviewFragmentRefused:
        """Log and build the refusal of a fragment.

        Args:
            pack (str): The pack that wrote the fragment.
            path (str): The fragment file, or its section of ``app.yaml``.
            reason (str): The reason, a sentence.

        Returns:
            SEInterviewFragmentRefused: The error to raise, its cause naming the pack, the file and the reason.
        """
        self.logger.error("The fragment %s of the pack %s is refused.", path, pack)
        return SEInterviewFragmentRefused(
            f"The pack {pack} adds nothing from {path}: {reason}",
            "Fix the fragment of the pack, which may only add options and questions to the catalogue.",
        )

    def _with_fragment(self, topic: Topic, fragment: FragmentTopic, pack: str, path: str) -> Dict[str, JsonValue]:
        """Add one fragment topic to a topic of the catalogue.

        Args:
            topic (Topic): The topic of the catalogue.
            fragment (FragmentTopic): What the pack adds to it.
            pack (str): The pack that wrote the fragment.
            path (str): The fragment file, or its section of ``app.yaml``.

        Returns:
            Dict[str, JsonValue]: The topic as data, with the options and questions added.

        Raises:
            SEInterviewFragmentRefused: If an option aims at an unknown question, or a question repeats an ID.
        """
        data: Dict[str, JsonValue] = topic.model_dump(mode="json")
        questions: List[Dict[str, JsonValue]] = [question.model_dump(mode="json") for question in topic.questions]
        for entry in fragment.options:
            question_id, options = entry.question_id, entry.options
            target = next((question for question in questions if question["id"] == question_id), None)
            if target is None:
                self.logger.error("The topic %s has no question %s.", topic.id, question_id)
                raise self._refuse_fragment(pack, path, f"the topic {topic.id} has no question {question_id}.")
            held = target["options"]
            if isinstance(held, list):
                held.extend(option.model_copy(update={"added_by": pack}).model_dump(mode="json") for option in options)
        for added in fragment.questions:
            if topic.question(added.id) is not None:
                self.logger.error("The topic %s already holds the question %s.", topic.id, added.id)
                raise self._refuse_fragment(pack, path, f"the topic {topic.id} already holds the question {added.id}.")
            questions.append(
                added.model_copy(
                    update={
                        "added_by": pack,
                        "condition": f"language:{pack}",
                        "options": [option.model_copy(update={"added_by": pack}) for option in added.options],
                    }
                ).model_dump(mode="json")
            )
        data["questions"] = list(questions)
        self.logger.debug("Added the fragment of the pack %s to %s.", pack, topic.id)
        return data

    ############################
    # Publicly Exposed Methods #
    ############################

    def add_fragment(self, catalog: Catalog, pack: str, folder: Path) -> Catalog:
        """Add the fragment of a pack to the catalogue.

        Args:
            catalog(``Catalog``): The catalogue to add to, which is left as it is.
            pack (str): The ID of the pack, which marks what it adds.
            folder (Path): The folder of the pack.

        Returns:
            A new, validated catalogue, or the same one when the pack has no fragment.

        Raises:
            SEInterviewFileMissing: If the fragment cannot be found once it exists.
            SEInterviewFileUnreadable: If the fragment cannot be read.
            SEInterviewFileUnparsable: If the fragment is not valid YAML.
            SEInterviewFileInvalid: If the fragment does not validate.
            SEInterviewFragmentRefused: If the fragment names a topic or a question the catalogue lacks, repeats a
                question, or breaks a rule of the catalogue.
        """
        path = folder / self.FRAGMENT_FILE
        source = str(path)
        if path.is_file():
            fragment = self.fragment_file.read(path)
        elif self.packs_folder is None and self.config.find(self.PACK_SECTION, pack, "interview") is not None:
            source = f"{self.config.path}, section {self.PACK_SECTION}.{pack}.interview"
            fragment = self._shipped_fragment(pack, source)
        else:
            self.logger.debug("The pack %s has no %s.", pack, self.FRAGMENT_FILE)
            return catalog
        changes: Dict[str, FragmentTopic] = {}
        for item in fragment.topics:
            if catalog.topic(item.topic) is None:
                self.logger.error("The catalogue has no topic %s.", item.topic)
                raise self._refuse_fragment(pack, source, f"the catalogue has no topic {item.topic}.")
            changes[item.topic] = item
        topics = [
            self._with_fragment(topic, changes[topic.id], pack, source)
            if topic.id in changes
            else topic.model_dump(mode="json")
            for topic in catalog.topics
        ]
        try:
            merged = Catalog.model_validate({"version": catalog.version, "topics": topics})
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("The catalogue refuses the pack %s: %s.", pack, type(error).__name__)
            raise self._refuse_fragment(pack, source, f"the catalogue refuses it ({type(error).__name__}).") from error
        self.logger.info("Added the pack %s to the catalogue.", pack)
        return merged

    def load(self, packs: Sequence[str] = ()) -> Catalog:
        """Load the catalogue and add the fragments of the chosen packs.

        Args:
            packs (Sequence[str]): The IDs of the chosen packs, in the order their fragments are added.

        Returns:
            The catalogue, functional topics first.

        Raises:
            SEInterviewFileMissing: If a part does not exist.
            SEInterviewFileUnreadable: If a part cannot be read.
            SEInterviewFileUnparsable: If a part is not valid YAML.
            SEInterviewFileInvalid: If a part has the wrong shape, or the catalogue does not validate.
            SEInterviewVersionMismatch: If the two parts have different versions.
            SEInterviewFragmentRefused: If a pack's fragment is refused.
        """
        if self.folder is None:
            where = self.config.path
            source_functional = f"{where}, section {self.CATALOG_SECTION}.functional"
            source_technical = f"{where}, section {self.CATALOG_SECTION}.technical"
            functional = self._part(source_functional, self._shipped(self.CATALOG_SECTION, "functional"))
            technical = self._part(source_technical, self._shipped(self.CATALOG_SECTION, "technical"))
        else:
            where = self.folder
            source_functional = str(self.folder / self.FUNCTIONAL_FILE)
            source_technical = str(self.folder / self.TECHNICAL_FILE)
            functional = self._disk_part(self.folder / self.FUNCTIONAL_FILE)
            technical = self._disk_part(self.folder / self.TECHNICAL_FILE)
        if functional["version"] != technical["version"]:
            self.logger.error("The parts %s and %s have different versions.", source_functional, source_technical)
            raise SEInterviewVersionMismatch(
                f"The parts {source_functional} and {source_technical} have different versions.",
                "Give both parts of the catalogue the same version.",
            )
        topics: List[JsonValue] = []
        for part in (functional, technical):
            items = part["topics"]
            if isinstance(items, list):
                topics.extend(items)
        catalog = self._validate(where, {"version": functional["version"], "topics": topics})
        for pack in packs:
            catalog = self.add_fragment(catalog, pack, (self.packs_folder or self._shipped_packs()) / pack)
        self.logger.info("Loaded the catalogue of %s with %d packs.", where, len(packs))
        return catalog
