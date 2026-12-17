from __future__ import annotations

from typing import Dict, List

import pytest

from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.module.setup.interview.catalog.catalog import CatalogFile

GROUP_RANGES = [
    ("conventions", 1, 9),
    ("harness", 10, 26),
    ("architecture", 27, 33),
    ("data", 34, 43),
    ("interfaces", 44, 46),
    ("security", 47, 52),
    ("ai", 53, 56),
    ("operations", 57, 64),
    ("quality", 65, 72),
    ("front-end", 73, 76),
]

SETS: Dict[str, List[str]] = {
    "FT-01": ["project.name", "project.description"],
    "TT-10": ["git.host"],
    "TT-11": [
        "git.main-branch",
        "git.development-branch",
        "git.branch-prefixes",
        "git.automerge-label",
        "git.keep-branches",
        "git.pull-request.labels",
    ],
    "FT-15": ["gui.interfaces"],
    "TT-76": ["gui"],
    "TT-26": [],
    "TT-49": [],
}

CONDITIONS: Dict[str, str] = {
    "FT-01": "always",
    "FT-14": "gui",
    "FT-15": "gui",
    "TT-72": "gui",
    "TT-73": "gui",
    "TT-74": "gui",
    "TT-75": "gui and answer:FT-06",
    "TT-76": "gui and existing",
    "TT-14": "module:board",
    "TT-39": "answer:FT-11",
    "TT-56": "answer:FT-20 or module:tickets",
    "FT-29": "existing",
}


class TestCatalogFileShipped:
    @pytest.fixture
    def catalog(self) -> Catalog:
        return CatalogFile().load()

    def test_the_functional_part_is_ft_01_to_ft_29_in_order(self, catalog: Catalog) -> None:
        assert [topic.id for topic in catalog.functional] == [f"FT-{n:02d}" for n in range(1, 30)]

    def test_the_technical_part_is_tt_01_to_tt_76_in_order(self, catalog: Catalog) -> None:
        assert [topic.id for topic in catalog.technical] == [f"TT-{n:02d}" for n in range(1, 77)]

    def test_the_functional_topics_come_before_the_technical_ones(self, catalog: Catalog) -> None:
        assert [topic.id for topic in catalog.topics] == [topic.id for topic in catalog.functional] + [
            topic.id for topic in catalog.technical
        ]

    def test_every_topic_has_a_question_and_every_question_an_option(self, catalog: Catalog) -> None:
        for topic in catalog.topics:
            assert topic.questions, topic.id
            for question in topic.questions:
                assert question.options, question.id

    def test_the_first_option_of_every_question_is_recommended_and_no_other(self, catalog: Catalog) -> None:
        for topic in catalog.topics:
            for question in topic.questions:
                flags = [option.recommended for option in question.options]
                assert flags == [True] + [False] * (len(flags) - 1), question.id

    def test_the_question_ids_follow_their_topic_in_order(self, catalog: Catalog) -> None:
        for topic in catalog.topics:
            ids = [question.id for question in topic.questions]
            assert ids == [f"{topic.id}.{n}" for n in range(1, len(ids) + 1)]

    @pytest.mark.parametrize(("topic_id", "keys"), sorted(SETS.items()))
    def test_a_topic_sets_the_harness_keys_of_its_page(self, catalog: Catalog, topic_id: str, keys: List[str]) -> None:
        topic = catalog.topic(topic_id)
        assert topic is not None
        assert topic.sets == keys

    @pytest.mark.parametrize(("topic_id", "condition"), sorted(CONDITIONS.items()))
    def test_a_topic_has_the_condition_of_its_page(self, catalog: Catalog, topic_id: str, condition: str) -> None:
        topic = catalog.topic(topic_id)
        assert topic is not None
        assert topic.condition == condition

    @pytest.mark.parametrize(("group", "first", "last"), GROUP_RANGES)
    def test_a_technical_topic_is_in_the_group_of_its_area(
        self, catalog: Catalog, group: str, first: int, last: int
    ) -> None:
        for number in range(first, last + 1):
            topic = catalog.topic(f"TT-{number:02d}")
            assert topic is not None
            assert topic.group == group, topic.id

    def test_a_functional_topic_has_no_group(self, catalog: Catalog) -> None:
        assert all(topic.group is None for topic in catalog.functional)

    def test_every_topic_becomes_at_least_one_page_kind(self, catalog: Catalog) -> None:
        for topic in catalog.topics:
            assert topic.becomes, topic.id

    def test_the_version_is_not_empty(self, catalog: Catalog) -> None:
        assert catalog.version.strip()

    def test_the_shipped_catalogue_holds_nothing_added_by_a_pack(self, catalog: Catalog) -> None:
        for topic in catalog.topics:
            for question in topic.questions:
                assert question.added_by is None, question.id
                assert all(option.added_by is None for option in question.options), question.id
