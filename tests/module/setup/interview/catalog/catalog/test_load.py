from __future__ import annotations

import pytest

from hscaffold.module.setup.interview.exception import (
    SEInterviewFileInvalid,
    SEInterviewFileMissing,
    SEInterviewVersionMismatch,
)
from tests.module.setup.interview.catalog.catalog.helpers import CatalogFolders


class TestCatalogFileLoad:
    def test_the_functional_topics_come_before_the_technical_ones(self, written: CatalogFolders) -> None:
        catalog = written.load()
        assert [topic.id for topic in catalog.topics] == ["FT-01", "FT-02", "TT-01", "TT-02"]
        assert [topic.id for topic in catalog.functional] == ["FT-01", "FT-02"]
        assert [topic.id for topic in catalog.technical] == ["TT-01", "TT-02"]

    def test_the_questions_options_and_sets_are_read(self, written: CatalogFolders) -> None:
        catalog = written.load()
        topic = catalog.topic("TT-01")
        assert topic is not None
        assert topic.group is not None
        assert topic.group.value == "conventions"
        assert topic.sets == ["languages"]
        assert [question.id for question in topic.questions] == ["TT-01.1", "TT-01.2"]
        first = topic.question("TT-01.1")
        assert first is not None
        assert [option.label for option in first.options] == ["Python", "Go"]
        functional = catalog.topic("FT-01")
        assert functional is not None
        assert functional.sets == ["project.name"]
        assert functional.condition == "always"

    def test_the_recommended_option_comes_first(self, written: CatalogFolders) -> None:
        catalog = written.load()
        for topic in catalog.topics:
            for question in topic.questions:
                assert question.options[0].recommended is True
                assert [option.recommended for option in question.options[1:]] == [False] * (len(question.options) - 1)

    def test_a_missing_part_is_refused(self, folders: CatalogFolders) -> None:
        folders.write_data(folders.folder / "functional.yaml", folders.functional())
        with pytest.raises(SEInterviewFileMissing) as error:
            folders.load()
        assert "technical.yaml" in error.value.cause

    @pytest.mark.parametrize("text", ["- one\n- two\n", "just a string\n", "42\n"])
    def test_a_part_that_is_not_a_mapping_is_refused_naming_the_file(self, folders: CatalogFolders, text: str) -> None:
        folders.write_data(folders.folder / "technical.yaml", folders.technical())
        folders.write_file(folders.folder / "functional.yaml", text)
        with pytest.raises(SEInterviewFileInvalid) as error:
            folders.load()
        assert "functional.yaml" in error.value.cause

    def test_parts_with_different_versions_are_refused_naming_both_files(self, folders: CatalogFolders) -> None:
        folders.write_data(folders.folder / "functional.yaml", folders.functional())
        folders.write_data(folders.folder / "technical.yaml", folders.technical(version="0.2.0"))
        with pytest.raises(SEInterviewVersionMismatch) as error:
            folders.load()
        assert "functional.yaml" in error.value.cause
        assert "technical.yaml" in error.value.cause

    def test_a_merged_catalogue_that_breaks_a_model_rule_is_refused_naming_the_folder(
        self, folders: CatalogFolders
    ) -> None:
        folders.write_data(folders.folder / "functional.yaml", folders.functional())
        folders.write_data(folders.folder / "technical.yaml", folders.technical(title="Product and vision"))
        with pytest.raises(SEInterviewFileInvalid) as error:
            folders.load()
        assert str(folders.folder) in error.value.cause

    def test_no_pack_adds_no_option_with_added_by(self, written: CatalogFolders) -> None:
        catalog = written.load([])
        added = [
            option.added_by
            for topic in catalog.topics
            for question in topic.questions
            for option in question.options
            if option.added_by is not None
        ]
        assert added == []

    def test_a_pack_adds_its_options_after_the_questions_own(self, written: CatalogFolders) -> None:
        topic = written.load(["demo"]).topic("TT-01")
        assert topic is not None
        question = topic.question("TT-01.2")
        assert question is not None
        assert [option.label for option in question.options] == ["Own tools", "Other tools", "Demo tool"]
        assert [option.added_by for option in question.options] == [None, None, "demo"]

    def test_a_pack_adds_its_question_after_the_topics_own(self, written: CatalogFolders) -> None:
        topic = written.load(["demo"]).topic("TT-01")
        assert topic is not None
        assert [question.id for question in topic.questions] == ["TT-01.1", "TT-01.2", "TT-01.3"]
        added = topic.question("TT-01.3")
        assert added is not None
        assert added.added_by == "demo"
        assert added.condition == "language:demo"
        assert [option.added_by for option in added.options] == ["demo", "demo"]

    def test_a_pack_with_no_interview_file_adds_nothing(self, written: CatalogFolders) -> None:
        written.write_pack("bare")
        assert written.load(["bare"]) == written.load([])
