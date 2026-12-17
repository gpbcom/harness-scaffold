from __future__ import annotations

from typing import Dict, List

import pytest

from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.module.setup.interview.catalog.catalog import CatalogFile

PYTHON: Dict[str, List[str]] = {
    "TT-01.2": ["uv, ruff, mypy and pytest"],
    "TT-28.1": ["FastAPI"],
}

TYPESCRIPT: Dict[str, List[str]] = {
    "TT-01.2": ["pnpm, Vite, ESLint, Prettier, Vitest and Playwright"],
    "TT-28.1": ["NestJS", "Fastify"],
    "TT-73.1": ["Vue 3 with TypeScript, Vite and Pinia", "React"],
}


def labels(catalog: Catalog, question_id: str) -> List[str]:
    topic = catalog.topic(question_id.split(".")[0])
    assert topic is not None
    question = topic.question(question_id)
    assert question is not None
    return [option.label for option in question.options]


def added(catalog: Catalog, question_id: str, pack: str) -> List[str]:
    topic = catalog.topic(question_id.split(".")[0])
    assert topic is not None
    question = topic.question(question_id)
    assert question is not None
    return [option.label for option in question.options if option.added_by == pack]


class TestCatalogFilePacks:
    @pytest.fixture
    def own(self) -> Catalog:
        return CatalogFile().load()

    @pytest.mark.parametrize(
        ("pack", "pinned"),
        [("python", PYTHON), ("typescript", TYPESCRIPT)],
    )
    def test_a_chosen_pack_adds_its_options_after_the_catalogues_own(
        self, own: Catalog, pack: str, pinned: Dict[str, List[str]]
    ) -> None:
        catalog = CatalogFile().load([pack])
        for question_id, extra in pinned.items():
            assert labels(catalog, question_id) == labels(own, question_id) + extra
            assert added(catalog, question_id, pack) == extra

    def test_the_python_pack_adds_nothing_to_the_front_end_framework(self, own: Catalog) -> None:
        catalog = CatalogFile().load(["python"])
        assert labels(catalog, "TT-73.1") == labels(own, "TT-73.1")

    def test_a_pack_that_is_not_chosen_adds_no_option(self, own: Catalog) -> None:
        catalog = CatalogFile().load(["python"])
        assert added(catalog, "TT-28.1", "typescript") == []
        assert labels(catalog, "TT-28.1") == [*labels(own, "TT-28.1"), "FastAPI"]

    def test_no_option_of_the_catalogue_without_packs_is_added_by_a_pack(self, own: Catalog) -> None:
        for topic in own.topics:
            for question in topic.questions:
                assert all(option.added_by is None for option in question.options), question.id

    def test_no_added_option_is_recommended(self) -> None:
        catalog = CatalogFile().load(["python", "typescript"])
        for topic in catalog.topics:
            for question in topic.questions:
                assert all(not option.recommended for option in question.options if option.added_by), question.id

    def test_both_packs_add_their_options_in_the_order_of_the_packs(self, own: Catalog) -> None:
        catalog = CatalogFile().load(["python", "typescript"])
        assert labels(catalog, "TT-28.1") == [*labels(own, "TT-28.1"), "FastAPI", "NestJS", "Fastify"]

    def test_the_topics_and_questions_are_the_same_with_or_without_packs(self, own: Catalog) -> None:
        catalog = CatalogFile().load(["python", "typescript"])
        assert [topic.id for topic in catalog.topics] == [topic.id for topic in own.topics]
        for topic in own.topics:
            other = catalog.topic(topic.id)
            assert other is not None
            assert [question.id for question in other.questions] == [question.id for question in topic.questions]

    def test_the_own_options_of_every_question_stay_in_place_and_in_order(self, own: Catalog) -> None:
        catalog = CatalogFile().load(["python", "typescript"])
        for topic in own.topics:
            for question in topic.questions:
                assert labels(catalog, question.id)[: len(question.options)] == [o.label for o in question.options]
