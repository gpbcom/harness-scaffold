from __future__ import annotations

from pathlib import Path
from typing import Dict

import pytest
from pydantic import JsonValue

from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.module.setup.interview.catalog.catalog import CatalogFile
from hscaffold.module.setup.interview.exception import SEInterviewFragmentRefused
from tests.module.setup.interview.catalog.catalog.helpers import CatalogFolders


class TestCatalogFragment:
    @staticmethod
    def a_catalog(tmp_path: Path) -> Catalog:
        folders = CatalogFolders(tmp_path)
        folders.write_all()
        return folders.load()

    def test_a_folder_with_no_interview_file_leaves_the_catalogue_unchanged(self, tmp_path: Path) -> None:
        catalog = self.a_catalog(tmp_path)
        bare = tmp_path / "bare"
        bare.mkdir()
        assert CatalogFile().add_fragment(catalog, "bare", bare) == catalog

    def test_a_missing_folder_leaves_the_catalogue_unchanged(self, tmp_path: Path) -> None:
        catalog = self.a_catalog(tmp_path)
        assert CatalogFile().add_fragment(catalog, "ghost", tmp_path / "ghost") == catalog

    def test_a_fragment_adds_its_options_and_questions_marked_with_the_pack(self, tmp_path: Path) -> None:
        catalog = self.a_catalog(tmp_path)
        result = CatalogFile().add_fragment(catalog, "demo", tmp_path / "packs" / "demo")
        topic = result.topic("TT-01")
        assert topic is not None
        question = topic.question("TT-01.2")
        assert question is not None
        assert [option.label for option in question.options] == ["Own tools", "Other tools", "Demo tool"]
        assert question.options[-1].added_by == "demo"
        added = topic.question("TT-01.3")
        assert added is not None
        assert (added.added_by, added.condition) == ("demo", "language:demo")

    @pytest.mark.parametrize(
        ("fragment", "named"),
        [
            ({"topics": [{"topic": "TT-99", "options": {"TT-99.1": [{"label": "X"}]}}]}, "TT-99"),
            ({"topics": [{"topic": "TT-01", "options": {"TT-01.9": [{"label": "X"}]}}]}, "TT-01.9"),
            (
                {
                    "topics": [
                        {
                            "topic": "TT-01",
                            "questions": [{"id": "TT-01.1", "text": "Again?", "options": [{"label": "X"}]}],
                        }
                    ]
                },
                "TT-01.1",
            ),
        ],
    )
    def test_a_fragment_naming_something_the_catalogue_lacks_is_refused(
        self, tmp_path: Path, fragment: Dict[str, JsonValue], named: str
    ) -> None:
        catalog = self.a_catalog(tmp_path)
        pack = CatalogFolders(tmp_path).write_pack("demo", fragment)
        with pytest.raises(SEInterviewFragmentRefused) as error:
            CatalogFile().add_fragment(catalog, "demo", pack)
        assert "demo" in error.value.cause
        assert "interview.yaml" in error.value.cause
        assert named in error.value.cause

    def test_nothing_of_the_catalogue_is_removed_or_reordered(self, tmp_path: Path) -> None:
        catalog = self.a_catalog(tmp_path)
        result = CatalogFile().add_fragment(catalog, "demo", tmp_path / "packs" / "demo")
        assert [topic.id for topic in result.topics] == [topic.id for topic in catalog.topics]
        for before in catalog.topics:
            after = result.topic(before.id)
            assert after is not None
            assert (after.title, after.condition, after.sets) == (before.title, before.condition, before.sets)
            kept = after.questions[: len(before.questions)]
            assert [question.id for question in kept] == [question.id for question in before.questions]
            for old, new in zip(before.questions, kept, strict=True):
                assert [option.label for option in new.options[: len(old.options)]] == [
                    option.label for option in old.options
                ]
