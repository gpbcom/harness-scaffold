from __future__ import annotations

# Standard library imports
from typing import Dict, List

# First-party imports
from hscaffold.model.module.setup.interview.question.option.option import QuestionOption
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic


class SampleQuestionSource:
    """A small question catalogue of three topics, for the tests of the interview."""

    def catalogue_version(self) -> str:
        return "1"

    def topics(self) -> List[InterviewTopic]:
        return [
            InterviewTopic(id="FT-01", title="Product vision", part=InterviewPart.FUNCTIONAL),
            InterviewTopic(id="TT-01", title="Languages", part=InterviewPart.TECHNICAL),
            InterviewTopic(id="TT-02", title="Git host", part=InterviewPart.TECHNICAL),
        ]

    def questions(self, topic_id: str) -> List[InterviewQuestion]:
        catalogue: Dict[str, List[InterviewQuestion]] = {
            "FT-01": [
                InterviewQuestion(
                    id="FT-01.1",
                    topic_id="FT-01",
                    topic_title="Product vision",
                    part=InterviewPart.FUNCTIONAL,
                    position=1,
                    total=1,
                    text="What does the product do?",
                )
            ],
            "TT-01": [
                InterviewQuestion(
                    id="TT-01.1",
                    topic_id="TT-01",
                    topic_title="Languages",
                    part=InterviewPart.TECHNICAL,
                    position=1,
                    total=2,
                    text="Which languages will the project use?",
                    options=[
                        QuestionOption(id="python", label="Python", recommended=True),
                        QuestionOption(id="typescript", label="TypeScript"),
                    ],
                    harness_key="languages",
                )
            ],
            "TT-02": [
                InterviewQuestion(
                    id="TT-02.1",
                    topic_id="TT-02",
                    topic_title="Git host",
                    part=InterviewPart.TECHNICAL,
                    position=2,
                    total=2,
                    text="Which Git host will the project use?",
                    options=[
                        QuestionOption(id="github", label="GitHub", recommended=True),
                        QuestionOption(id="gitlab", label="GitLab"),
                        QuestionOption(id="bitbucket", label="Bitbucket"),
                    ],
                    harness_key="git.host",
                )
            ],
        }
        return list(catalogue.get(topic_id, []))
