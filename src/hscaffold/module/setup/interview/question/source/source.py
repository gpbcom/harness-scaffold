from __future__ import annotations

# Standard library imports
from typing import List, Protocol

# First-party imports
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic


class QuestionSource(Protocol):
    """The catalogue the interview reads its topics and questions from.

    Notes:
        - The interview depends on this protocol, so that it does not wait for the topic catalogue itself.
    """

    def catalogue_version(self) -> str:
        """Give the version of the catalogue.

        Returns:
            str: The version.
        """
        ...

    def topics(self) -> List[InterviewTopic]:
        """Give every topic of the catalogue.

        Returns:
            List[InterviewTopic]: The topics, functional first, each ``pending`` with no answer.
        """
        ...

    def questions(self, topic_id: str) -> List[InterviewQuestion]:
        """Give the questions of one topic.

        Args:
            topic_id (str): The id of the topic.

        Returns:
            List[InterviewQuestion]: The topic's questions, in order.
        """
        ...
