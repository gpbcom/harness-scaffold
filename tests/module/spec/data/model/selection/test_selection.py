from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.module.spec.data.model.check.check import DataModelCheck
from hscaffold.module.spec.data.model.selection.selection import DataModelSelection
from tests.module.spec.data.model.check.helpers import DataModelProject


class TestDataModelSelection:
    FOLDER = "docs/specs"

    def test_the_page_pattern_names_the_entity_pages_of_a_data_folder(self) -> None:
        assert DataModelSelection.PAGE_PATTERN == r"(^|/)data/e-[^/]+\.md$"

    def test_only_the_changed_entity_pages_below_the_folder_are_kept_relative_to_it(self) -> None:
        changed = [
            "docs/specs/02-functional/f01-a/data/e-f1-01-first.md",
            "docs/specs/02-functional/f01-a/README.md",
            "docs/specs/02-functional/f01-a/use-cases/uc-f1-01-x.md",
            "docs/specs/data/e-f2-01-second.md",
            "docs/specs/data/README.md",
            "docs/other/data/e-f3-01-third.md",
            "docs/specs-old/data/e-f4-01-fourth.md",
            "src/hscaffold/data/e-f5-01-fifth.md",
        ]
        assert DataModelSelection().pages(changed, self.FOLDER) == [
            "02-functional/f01-a/data/e-f1-01-first.md",
            "data/e-f2-01-second.md",
        ]

    def test_the_pages_are_sorted_and_distinct(self) -> None:
        changed = ["docs/specs/data/e-b.md", "docs/specs/data/e-a.md", "docs/specs/data/e-b.md"]
        assert DataModelSelection().pages(changed, self.FOLDER) == ["data/e-a.md", "data/e-b.md"]

    @pytest.mark.parametrize(
        "changed",
        [
            [],
            ["docs/specs/README.md"],
            ["docs/specs/data/notes.md"],
            ["docs/specs/data/e-a.txt"],
            ["docs/specs/e-a.md"],
        ],
        ids=["nothing", "readme", "no-e-prefix", "not-markdown", "no-data-folder"],
    )
    def test_no_entity_page_gives_no_page_and_no_check(self, tmp_path: Path, changed: List[str]) -> None:
        assert DataModelSelection().pages(changed, self.FOLDER) == []
        assert DataModelSelection().check(tmp_path, changed, self.FOLDER, []) is None

    def test_a_changed_entity_page_gives_a_data_model_check(self, tmp_path: Path) -> None:
        changed = [f"{self.FOLDER}/data/e-a.md"]
        check = DataModelSelection().check(tmp_path, changed, self.FOLDER, [])
        assert isinstance(check, DataModelCheck)
        assert check.NAME is ClarificationCheck.DATA_MODEL

    def test_the_check_is_limited_to_the_changed_pages(self, tmp_path: Path) -> None:
        project = DataModelProject(tmp_path, conflict=False)
        models = [
            project.code_model("HarnessConfiguration", 3, ["name", "port", "first"]),
            project.code_model("SetupStep", 9, ["name", "port", "second"]),
        ]
        pack = project.pack(*models)
        changed = [f"{self.FOLDER}/{project.ENTITY_TWO}"]

        check = DataModelSelection().check(project.root, changed, self.FOLDER, [pack])
        assert check is not None
        found = check.questions(project.tree(), project.config())

        assert [finding.page for finding in found] == [project.ENTITY_TWO]
        assert "second" in found[0].finding
