from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest
import yaml

from tests.e2e.benchmark.measure.ambiguity.ambiguity import AmbiguityCount


class TestAmbiguityCount:
    def seeded_file(self, tmp_path: Path, items: List[Dict[str, str]]) -> Path:
        path = tmp_path / "seeded.yaml"
        path.write_text(yaml.safe_dump(items), encoding="utf-8")
        return path

    def an_item(self, identifier: str, kind: str, marker: str) -> Dict[str, str]:
        return {"id": identifier, "kind": kind, "marker": marker}

    def test_a_marker_is_found_whatever_its_case(self, tmp_path: Path) -> None:
        path = self.seeded_file(tmp_path, [self.an_item("a-1", "vague-word", "Quickly Enough")])
        assert AmbiguityCount(path).found("Is QUICKLY enough a number?") == ["a-1"]

    def test_the_found_ids_are_sorted(self, tmp_path: Path) -> None:
        items = [
            self.an_item("c-3", "placeholder", "to be decided"),
            self.an_item("a-1", "vague-word", "fast"),
            self.an_item("b-2", "contradictions", "never deleted"),
            self.an_item("d-4", "vague-word", "several"),
        ]
        text = "It is to be decided. It is never deleted, and fast."
        assert AmbiguityCount(self.seeded_file(tmp_path, items)).found(text) == ["a-1", "b-2", "c-3"]

    def test_every_kind_is_listed_with_zero_for_those_not_found(self, tmp_path: Path) -> None:
        items = [
            self.an_item("a-1", "vague-word", "fast"),
            self.an_item("a-2", "vague-word", "several"),
            self.an_item("b-1", "placeholder", "to be decided"),
        ]
        counted = AmbiguityCount(self.seeded_file(tmp_path, items)).by_kind("fast, or several?")
        assert AmbiguityCount.KINDS == (
            "vague-word",
            "placeholder",
            "contradictions",
            "terminology-drift",
            "corpus-meaning",
        )
        assert counted == {**{kind: 0 for kind in AmbiguityCount.KINDS}, "vague-word": 2}

    @pytest.mark.parametrize(
        "items",
        [
            [{"id": "a-1", "kind": "spelling", "marker": "fast"}],
            [
                {"id": "a-1", "kind": "vague-word", "marker": "fast"},
                {"id": "a-1", "kind": "placeholder", "marker": "later"},
            ],
            [{"id": "a-1", "kind": "vague-word", "marker": ""}],
        ],
        ids=["an-unknown-kind", "a-repeated-id", "an-empty-marker"],
    )
    def test_a_wrong_seeded_item_is_refused(self, tmp_path: Path, items: List[Dict[str, str]]) -> None:
        path = self.seeded_file(tmp_path, items)
        with pytest.raises(ValueError, match=r"\S"):
            AmbiguityCount(path)
