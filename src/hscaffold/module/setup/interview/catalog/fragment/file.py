from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.model.module.setup.interview.fragment.fragment import Fragment
from hscaffold.model.module.setup.interview.fragment.topic.topic import FragmentTopic
from hscaffold.model.module.setup.interview.topic.topic import Topic
from hscaffold.module.setup.exception import SEInterviewFragmentRefused
from hscaffold.module.setup.interview.catalog.file import InterviewFile


class FragmentFile(InterviewFile[Fragment]):
    """Reads a language pack's ``interview.yaml`` and adds it to a catalogue.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the fragment file in a pack's folder.
        logger (Logger): The logger of the file.

    Notes:
        - A fragment only adds options and questions, after the catalogue's own, and never removes anything.
        - **No value of the file is logged**, only the pack, the path and the IDs.
    """

    FILE_NAME: ClassVar[str] = "interview.yaml"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader of language pack fragments.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(Fragment)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, pack: str, path: Path, reason: str) -> SEInterviewFragmentRefused:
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

    def _topic(self, topic: Topic, fragment: FragmentTopic, pack: str, path: Path) -> Dict[str, JsonValue]:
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
                raise self._refuse(pack, path, f"the topic {topic.id} has no question {question_id}.")
            held = target["options"]
            if isinstance(held, list):
                held.extend(option.model_copy(update={"added_by": pack}).model_dump(mode="json") for option in options)
        for added in fragment.questions:
            if topic.question(added.id) is not None:
                self.logger.error("The topic %s already holds the question %s.", topic.id, added.id)
                raise self._refuse(pack, path, f"the topic {topic.id} already holds the question {added.id}.")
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

    def add(self, catalog: Catalog, pack: str, folder: Path) -> Catalog:
        """Add the fragment of a pack to the catalogue.

        Args:
            catalog(CatalogueModel): The catalogue to add to, which is left as it is.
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
        path = folder / self.FILE_NAME
        if not path.is_file():
            self.logger.debug("The pack %s has no %s.", pack, self.FILE_NAME)
            return catalog
        fragment = self.read(path)
        changes: Dict[str, FragmentTopic] = {}
        for item in fragment.topics:
            if catalog.topic(item.topic) is None:
                self.logger.error("The catalogue has no topic %s.", item.topic)
                raise self._refuse(pack, path, f"the catalogue has no topic {item.topic}.")
            changes[item.topic] = item
        topics = [
            self._topic(topic, changes[topic.id], pack, path) if topic.id in changes else topic.model_dump(mode="json")
            for topic in catalog.topics
        ]
        try:
            merged = Catalog.model_validate({"version": catalog.version, "topics": topics})
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("The catalogue refuses the pack %s: %s.", pack, type(error).__name__)
            raise self._refuse(pack, path, f"the catalogue refuses it ({type(error).__name__}).") from error
        self.logger.info("Added the pack %s to the catalogue.", pack)
        return merged
