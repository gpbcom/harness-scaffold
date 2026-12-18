from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.spec.inventory.owner.owner import SpecInventoryOwner


class TestOwner:
    OWNERS: Dict[str, str] = {"api": "F4", "api/legacy": "T01", "web": "F9"}

    @pytest.mark.parametrize(
        ("citations", "expected"),
        [
            (["UC-F4-01"], "F4"),
            (["UC-F4-01", "BR-F4-01", "REQ-T01-06"], "F4"),
            (["REQ-T01-06", "UC-F4-01", "BR-F4-01"], "F4"),
            (["REQ-T01-06", "UC-F4-01"], "T01"),
            (["UC-F4-01", "REQ-T01-06"], "F4"),
            (["D1", "REQ-T01-06"], "T01"),
        ],
    )
    def test_the_owner_is_the_one_the_citations_name_most_and_the_first_cited_on_a_tie(
        self, citations: List[str], expected: str
    ) -> None:
        owner = SpecInventoryOwner(self.OWNERS)

        assert owner.owner_of("web/screen.ts", citations) == expected

    def test_citations_win_over_the_folder_of_the_file(self) -> None:
        owner = SpecInventoryOwner(self.OWNERS)

        assert owner.owner_of("web/screen.ts", ["REQ-T01-06"]) == "T01"

    @pytest.mark.parametrize(
        ("file", "expected"),
        [
            ("api/routes.py", "F4"),
            ("api/legacy/old.py", "T01"),
            ("api/legacy/deep/older.py", "T01"),
            ("web/src/screen.ts", "F9"),
        ],
    )
    def test_a_file_without_a_citation_takes_the_owner_of_the_longest_folder_that_holds_it(
        self, file: str, expected: str
    ) -> None:
        owner = SpecInventoryOwner(self.OWNERS)

        assert owner.owner_of(file, []) == expected

    def test_an_id_that_names_no_owner_leaves_the_folder_to_decide(self) -> None:
        owner = SpecInventoryOwner(self.OWNERS)

        assert owner.owner_of("api/routes.py", ["D1"]) == "F4"

    def test_folders_are_compared_by_whole_path_segments(self) -> None:
        owner = SpecInventoryOwner(self.OWNERS)

        assert owner.owner_of("apigw/routes.py", []) == "unowned"
        assert owner.owner_of("api_old/routes.py", []) == "unowned"

    def test_a_file_in_no_listed_folder_is_unowned(self) -> None:
        owner = SpecInventoryOwner(self.OWNERS)

        assert owner.owner_of("jobs/nightly.py", ["D1"]) == "unowned"

    def test_no_owners_at_all_leaves_every_file_unowned(self) -> None:
        owner = SpecInventoryOwner({})

        assert owner.owner_of("api/routes.py", []) == "unowned"

    def test_the_dot_folder_holds_every_file_but_a_longer_folder_wins(self) -> None:
        owner = SpecInventoryOwner({".": "T01", "api": "F4"})

        assert owner.owner_of("jobs/nightly.py", []) == "T01"
        assert owner.owner_of("setup.py", []) == "T01"
        assert owner.owner_of("api/routes.py", []) == "F4"
