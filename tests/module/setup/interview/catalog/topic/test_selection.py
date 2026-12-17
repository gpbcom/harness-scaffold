from __future__ import annotations

from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.model.module.setup.interview.project.fact.facts import ProjectFacts
from hscaffold.module.setup.interview.catalog.topic.selection import TopicSelection


class TestTopicSelection:
    def _question(
        self,
        question_id: str,
        condition: Optional[str] = None,
        added_by: Optional[str] = None,
        labels: Optional[List[str]] = None,
        python_option: bool = False,
    ) -> Dict[str, JsonValue]:
        options: List[JsonValue] = [
            {"label": label, "recommended": index == 0} for index, label in enumerate(labels or ["Yes", "No"])
        ]
        if python_option:
            options.append({"label": "Python only", "added-by": "python"})
        raw: Dict[str, JsonValue] = {"id": question_id, "text": f"Question {question_id}?", "options": options}
        if condition:
            raw["condition"] = condition
        if added_by:
            raw["added-by"] = added_by
        return raw

    def _topic(self, topic_id: str, condition: str, questions: List[Dict[str, JsonValue]]) -> Dict[str, JsonValue]:
        functional = topic_id.startswith("FT")
        raw: Dict[str, JsonValue] = {
            "id": topic_id,
            "part": "functional" if functional else "technical",
            "title": f"Topic {topic_id}",
            "condition": condition,
            "questions": list(questions),
            "sets": ["project.name"],
            "becomes": ["vision"],
        }
        if not functional:
            raw["group"] = "conventions"
        return raw

    def _catalog(self) -> Catalog:
        return Catalog.model_validate(
            {
                "version": "1",
                "topics": [
                    self._topic(
                        "FT-01",
                        "always",
                        [self._question("FT-01.1"), self._question("FT-01.2", condition="gui")],
                    ),
                    self._topic("FT-02", "gui", [self._question("FT-02.1")]),
                    self._topic("FT-03", "existing", [self._question("FT-03.1")]),
                    self._topic(
                        "TT-01",
                        "always",
                        [
                            self._question("TT-01.1", labels=["Own", "Other"], python_option=True),
                            self._question("TT-01.2", condition="language:python", added_by="python"),
                        ],
                    ),
                    self._topic("TT-02", "module:qa", [self._question("TT-02.1")]),
                    self._topic("TT-03", "answer:FT-01", [self._question("TT-03.1")]),
                    self._topic("TT-04", "gui and answer:FT-01", [self._question("TT-04.1")]),
                    self._topic("TT-05", "answer:FT-02 or module:tickets", [self._question("TT-05.1")]),
                ],
            }
        )

    def _ids(self, catalog: Catalog, facts: ProjectFacts) -> List[str]:
        return [topic.id for topic in TopicSelection().select(catalog, facts)]

    def test_a_project_without_a_gui_gets_neither_the_gui_topic_nor_the_gui_question(self) -> None:
        topics = TopicSelection().select(self._catalog(), ProjectFacts())
        assert "FT-02" not in [topic.id for topic in topics]
        first = next(topic for topic in topics if topic.id == "FT-01")
        assert [question.id for question in first.questions] == ["FT-01.1"]

    def test_a_project_with_a_gui_gets_the_gui_topic_and_the_gui_question(self) -> None:
        topics = TopicSelection().select(self._catalog(), ProjectFacts(gui=True))
        assert "FT-02" in [topic.id for topic in topics]
        first = next(topic for topic in topics if topic.id == "FT-01")
        assert [question.id for question in first.questions] == ["FT-01.1", "FT-01.2"]

    def test_without_languages_the_python_option_and_question_are_absent(self) -> None:
        topics = TopicSelection().select(self._catalog(), ProjectFacts(languages=[]))
        technical = next(topic for topic in topics if topic.id == "TT-01")
        assert [question.id for question in technical.questions] == ["TT-01.1"]
        assert [option.label for option in technical.questions[0].options] == ["Own", "Other"]

    def test_with_python_the_python_option_and_question_follow_the_catalogues_own(self) -> None:
        topics = TopicSelection().select(self._catalog(), ProjectFacts(languages=["python"]))
        technical = next(topic for topic in topics if topic.id == "TT-01")
        assert [question.id for question in technical.questions] == ["TT-01.1", "TT-01.2"]
        assert [option.label for option in technical.questions[0].options] == ["Own", "Other", "Python only"]

    def test_another_language_does_not_bring_the_python_additions(self) -> None:
        topics = TopicSelection().select(self._catalog(), ProjectFacts(languages=["typescript"]))
        technical = next(topic for topic in topics if topic.id == "TT-01")
        assert [question.id for question in technical.questions] == ["TT-01.1"]

    @pytest.mark.parametrize(
        ("topic_id", "held", "unheld"),
        [
            ("TT-02", ProjectFacts(modules=["qa"]), ProjectFacts(modules=["tickets"])),
            ("FT-03", ProjectFacts(existing=True), ProjectFacts()),
            ("TT-03", ProjectFacts(opening_answers=["FT-01"]), ProjectFacts(opening_answers=["FT-02"])),
        ],
    )
    def test_a_topic_is_asked_only_when_the_facts_say_so(
        self, topic_id: str, held: ProjectFacts, unheld: ProjectFacts
    ) -> None:
        catalog = self._catalog()
        assert topic_id in self._ids(catalog, held)
        assert topic_id not in self._ids(catalog, unheld)

    @pytest.mark.parametrize(
        ("facts", "asked"),
        [
            (ProjectFacts(gui=True, opening_answers=["FT-01"]), True),
            (ProjectFacts(gui=True), False),
            (ProjectFacts(opening_answers=["FT-01"]), False),
            (ProjectFacts(), False),
        ],
    )
    def test_and_needs_both_terms(self, facts: ProjectFacts, asked: bool) -> None:
        assert ("TT-04" in self._ids(self._catalog(), facts)) is asked

    @pytest.mark.parametrize(
        ("facts", "asked"),
        [
            (ProjectFacts(opening_answers=["FT-02"]), True),
            (ProjectFacts(modules=["tickets"]), True),
            (ProjectFacts(opening_answers=["FT-02"], modules=["tickets"]), True),
            (ProjectFacts(), False),
        ],
    )
    def test_or_needs_either_term(self, facts: ProjectFacts, asked: bool) -> None:
        assert ("TT-05" in self._ids(self._catalog(), facts)) is asked

    @pytest.mark.parametrize(
        ("condition", "facts", "expected"),
        [
            ("always", ProjectFacts(), True),
            ("gui", ProjectFacts(gui=True), True),
            ("gui", ProjectFacts(), False),
            ("existing", ProjectFacts(existing=True), True),
            ("existing", ProjectFacts(), False),
            ("module:qa", ProjectFacts(modules=["qa", "rules"]), True),
            ("module:qa", ProjectFacts(modules=["rules"]), False),
            ("language:python", ProjectFacts(languages=["python"]), True),
            ("language:python", ProjectFacts(languages=[]), False),
            ("language:fortran", ProjectFacts(languages=["fortran"]), True),
            ("language:android", ProjectFacts(languages=["android"]), True),
            ("answer:FT-01", ProjectFacts(opening_answers=["FT-01"]), True),
            ("answer:FT-01", ProjectFacts(opening_answers=["FT-02"]), False),
            ("gui and existing", ProjectFacts(gui=True, existing=True), True),
            ("gui and existing", ProjectFacts(gui=True), False),
            ("gui or existing", ProjectFacts(existing=True), True),
            ("gui or existing", ProjectFacts(), False),
            ("gui and existing or module:qa", ProjectFacts(modules=["qa"]), True),
            ("gui and existing or module:qa", ProjectFacts(gui=True), False),
        ],
    )
    def test_holds_judges_each_term(self, condition: str, facts: ProjectFacts, expected: bool) -> None:
        assert TopicSelection().holds(condition, facts) is expected

    def test_the_order_of_the_catalogue_is_kept(self) -> None:
        facts = ProjectFacts(
            gui=True,
            existing=True,
            modules=["qa", "tickets"],
            languages=["python"],
            opening_answers=["FT-01", "FT-02"],
        )
        ids = self._ids(self._catalog(), facts)
        assert ids == ["FT-01", "FT-02", "FT-03", "TT-01", "TT-02", "TT-03", "TT-04", "TT-05"]

    def test_the_catalogue_itself_is_not_changed(self) -> None:
        catalog = self._catalog()
        before = catalog.model_dump()
        selected = TopicSelection().select(catalog, ProjectFacts())
        assert catalog.model_dump() == before
        assert len(catalog.topics) == 8
        assert all(topic is not catalog.topic(topic.id) for topic in selected)
