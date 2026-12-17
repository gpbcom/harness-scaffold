from __future__ import annotations

from typing import Dict, List, Optional, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.model.engine.managed.pack.ownership.exception import (
    SEInvalidPackOwnershipException,
    SEPackOwnershipInvalidFolders,
    SEPackOwnershipInvalidPack,
)
from hscaffold.model.engine.managed.pack.ownership.ownership import PackOwnership

Value = Union[str, int, bool, List[str], List[int], None]


class TestPackOwnership:
    def test_defaults(self) -> None:
        ownership = PackOwnership.model_validate({"pack": "python"})
        assert ownership.folders == ["."]
        assert PackOwnership.model_fields["pack"].is_required()

    def test_full_valid_construction(self) -> None:
        ownership = PackOwnership.model_validate({"pack": " python ", "folders": ["backend", "tools/cli"]})
        assert ownership.pack == "python"
        assert ownership.folders == ["backend", "tools/cli"]

    def test_none_becomes_the_default(self) -> None:
        assert PackOwnership.model_validate({"pack": "python", "folders": None}).folders == ["."]

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("pack", "", SEPackOwnershipInvalidPack),
            ("pack", "   ", SEPackOwnershipInvalidPack),
            ("pack", True, SEPackOwnershipInvalidPack),
            ("pack", 7, SEPackOwnershipInvalidPack),
            ("folders", [], SEPackOwnershipInvalidFolders),
            ("folders", "backend", SEPackOwnershipInvalidFolders),
            ("folders", 7, SEPackOwnershipInvalidFolders),
            ("folders", [7], SEPackOwnershipInvalidFolders),
            ("folders", [""], SEPackOwnershipInvalidFolders),
            ("folders", ["   "], SEPackOwnershipInvalidFolders),
            ("folders", ["a\\b"], SEPackOwnershipInvalidFolders),
            ("folders", ["/x"], SEPackOwnershipInvalidFolders),
            ("folders", ["C:/x"], SEPackOwnershipInvalidFolders),
            ("folders", ["a//b"], SEPackOwnershipInvalidFolders),
            ("folders", ["a/./b"], SEPackOwnershipInvalidFolders),
            ("folders", ["../a"], SEPackOwnershipInvalidFolders),
            ("folders", ["a/../b"], SEPackOwnershipInvalidFolders),
            ("folders", [".", "backend"], SEPackOwnershipInvalidFolders),
            ("folders", ["backend", "Backend"], SEPackOwnershipInvalidFolders),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Value, exception: Type[SEInvalidPackOwnershipException]
    ) -> None:
        values: Dict[str, Value] = {"pack": "python"}
        values[field] = value
        with pytest.raises(exception):
            PackOwnership.model_validate(values)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PackOwnership.model_validate({"pack": "python", "extra": 1})

    def test_round_trip(self) -> None:
        ownership = PackOwnership.model_validate({"pack": "python", "folders": ["backend", "tools"]})
        assert PackOwnership.model_validate(ownership.model_dump(mode="json")) == ownership

    def test_a_trailing_slash_is_removed(self) -> None:
        assert PackOwnership.model_validate({"pack": "python", "folders": ["backend/"]}).folders == ["backend"]

    def test_a_refusal_exits_with_the_usage_code(self) -> None:
        with pytest.raises(SEPackOwnershipInvalidPack) as caught:
            PackOwnership.model_validate({"pack": ""})
        assert caught.value.exit_code == 2

    @pytest.mark.parametrize(
        ("folders", "path", "expected"),
        [
            (["backend"], "backend/x.py", True),
            (["backend"], "backend/a/b.py", True),
            (["backend"], "backend", True),
            (["backend"], "Backend/X.py", True),
            (["backend"], "backend2/x", False),
            (["backend"], "frontend/x", False),
            (["backend", "tools"], "tools/x", True),
            (["."], "anything/at/all.txt", True),
        ],
    )
    def test_owns_a_file_in_a_folder_or_below_it(self, folders: List[str], path: str, expected: bool) -> None:
        assert PackOwnership.model_validate({"pack": "p", "folders": folders}).owns(path) is expected

    def test_the_default_owns_everything(self) -> None:
        assert PackOwnership.model_validate({"pack": "p"}).owns("a/b/c") is True

    @pytest.mark.parametrize(
        ("mine", "theirs", "expected"),
        [
            (["backend"], ["backend"], "backend"),
            (["backend/api"], ["backend"], "backend/api"),
            (["backend"], ["backend/api"], "backend"),
            (["Backend"], ["backend"], "Backend"),
            (["."], ["backend"], "."),
            (["backend"], ["."], "backend"),
            (["frontend", "backend"], ["backend"], "backend"),
            (["backend"], ["frontend"], None),
            (["backend"], ["backend2"], None),
        ],
    )
    def test_overlaps_returns_the_shared_folder(
        self, mine: List[str], theirs: List[str], expected: Optional[str]
    ) -> None:
        first = PackOwnership.model_validate({"pack": "a", "folders": mine})
        second = PackOwnership.model_validate({"pack": "b", "folders": theirs})
        assert first.overlaps(second) == expected
