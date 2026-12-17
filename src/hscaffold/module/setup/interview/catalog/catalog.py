from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.model.module.setup.interview.fragment.fragment import Fragment
from hscaffold.model.module.setup.interview.fragment.topic.topic import FragmentTopic
from hscaffold.model.module.setup.interview.topic.topic import Topic
from hscaffold.module.setup.interview.catalog.file import InterviewFile
from hscaffold.module.setup.interview.exception import (
    SEInterviewFileInvalid,
    SEInterviewFragmentRefused,
    SEInterviewVersionMismatch,
)


class CatalogFile(InterviewFile[Catalog]):
    """The question catalogue shipped with the tool, with the ``interview.yaml`` fragments of the chosen packs.

    Attributes:
        FUNCTIONAL_FILE (ClassVar[str]): The file of the functional part.
        TECHNICAL_FILE (ClassVar[str]): The file of the technical part.
        FRAGMENT_FILE (ClassVar[str]): The name of the fragment file in a pack's folder.
        folder (Path): The folder of the two parts.
        packs_folder (Path): The folder that holds one folder per pack.
        fragment_file (InterviewFile[Fragment]): The reader of a pack's fragment.
        logger (Logger): The logger of the file.

    Notes:
        - A fragment only adds options and questions, after the catalogue's own, and never removes anything.
        - **No value of the files is logged**, only packs, paths and IDs.
    """

    FUNCTIONAL_FILE: ClassVar[str] = "functional.yaml"
    TECHNICAL_FILE: ClassVar[str] = "technical.yaml"
    FRAGMENT_FILE: ClassVar[str] = "interview.yaml"

    def __init__(
        self,
        folder: Optional[Path] = None,
        packs_folder: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the catalogue.

        Args:
            folder (Optional[Path]): The folder of the two parts, the one of this file by default.
            packs_folder (Optional[Path]): The folder of the packs, ``hscaffold/extension/pack`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(Catalog)
        self.logger = logger if logger else getLogger(__name__)
        self.folder = folder if folder else Path(__file__).resolve().parent
        self.packs_folder = packs_folder if packs_folder else Path(__file__).resolve().parents[4] / "extension" / "pack"
        self.fragment_file = InterviewFile(Fragment)

    ############################
    # Internal Helpers Methods #
    ############################

    def _part(self, path: Path) -> Dict[str, JsonValue]:
        """Read one part of the catalogue.

        Args:
            path (Path): The file of the part.

        Returns:
            Dict[str, JsonValue]: The mapping with a version and a list of topics.

        Raises:
            SEInterviewFileInvalid: If the file is not a mapping of a version and a list of topics.
        """
        data = self._parse(path, self._read(path))
        if isinstance(data, dict) and "version" in data and isinstance(data.get("topics"), list):
            return data
        self.logger.error("The file %s is not a mapping of a version and topics.", path)
        raise SEInterviewFileInvalid(
            f"{path} is not a mapping of a version and a list of topics.",
            "Write the file as a mapping with the keys version and topics.",
        )

    def _refuse_fragment(self, pack: str, path: Path, reason: str) -> SEInterviewFragmentRefused:
        """Log and build the refusal of a fragment.

        Args:
            pack (str): The pack that wrote the fragment.
            path (Path): The fragment file.
            reason (str): The reason, a sentence.

        Returns:
            SEInterviewFragmentRefused: The error to raise, its cause naming the pack, the file and the reason.
        """
        self.logger.error("The fragment %s of the pack %s is refused.", path, pack)
        return SEInterviewFragmentRefused(
            f"The pack {pack} adds nothing from {path}: {reason}",
            "Fix the fragment of the pack, which may only add options and questions to the catalogue.",
        )

    def _with_fragment(self, topic: Topic, fragment: FragmentTopic, pack: str, path: Path) -> Dict[str, JsonValue]:
        """Add one fragment topic to a topic of the catalogue.

        Args:
            topic (Topic): The topic of the catalogue.
            fragment (FragmentTopic): What the pack adds to it.
            pack (str): The pack that wrote the fragment.
            path (Path): The fragment file.

        Returns:
            Dict[str, JsonValue]: The topic as data, with the options and questions added.

        Raises:
            SEInterviewFragmentRefused: If an option aims at an unknown question, or a question repeats an ID.
        """
        data: Dict[str, JsonValue] = topic.model_dump(mode="json")
        questions: List[Dict[str, JsonValue]] = [question.model_dump(mode="json") for question in topic.questions]
        for question_id, options in fragment.options.items():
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
        if not path.is_file():
            self.logger.debug("The pack %s has no %s.", pack, self.FRAGMENT_FILE)
            return catalog
        fragment = self.fragment_file.read(path)
        changes: Dict[str, FragmentTopic] = {}
        for item in fragment.topics:
            if catalog.topic(item.topic) is None:
                self.logger.error("The catalogue has no topic %s.", item.topic)
                raise self._refuse_fragment(pack, path, f"the catalogue has no topic {item.topic}.")
            changes[item.topic] = item
        topics = [
            self._with_fragment(topic, changes[topic.id], pack, path)
            if topic.id in changes
            else topic.model_dump(mode="json")
            for topic in catalog.topics
        ]
        try:
            merged = Catalog.model_validate({"version": catalog.version, "topics": topics})
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("The catalogue refuses the pack %s: %s.", pack, type(error).__name__)
            raise self._refuse_fragment(pack, path, f"the catalogue refuses it ({type(error).__name__}).") from error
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
        functional_path = self.folder / self.FUNCTIONAL_FILE
        technical_path = self.folder / self.TECHNICAL_FILE
        functional = self._part(functional_path)
        technical = self._part(technical_path)
        if functional["version"] != technical["version"]:
            self.logger.error("The files %s and %s have different versions.", functional_path, technical_path)
            raise SEInterviewVersionMismatch(
                f"The files {functional_path} and {technical_path} have different versions.",
                "Give both parts of the catalogue the same version.",
            )
        topics: List[JsonValue] = []
        for part in (functional, technical):
            items = part["topics"]
            if isinstance(items, list):
                topics.extend(items)
        catalog = self._validate(self.folder, {"version": functional["version"], "topics": topics})
        for pack in packs:
            catalog = self.add_fragment(catalog, pack, self.packs_folder / pack)
        self.logger.info("Loaded the catalogue of %s with %d packs.", self.folder, len(packs))
        return catalog
