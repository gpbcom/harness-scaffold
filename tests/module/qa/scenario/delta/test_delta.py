from __future__ import annotations

from typing import Dict, List, Optional

import pytest

from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.module.qa.release.delta.delta import ReleaseDelta
from hscaffold.model.module.qa.release.manifest.manifest import ReleaseManifest
from hscaffold.module.qa.scenario.delta.delta import ReleaseDeltaBuilder


class TestReleaseDeltaBuilder:
    CHECKSUM = "a" * 64

    @staticmethod
    def _manifest(release: str, delivers: List[str], later: Optional[Dict[str, str]] = None) -> ReleaseManifest:
        return ReleaseManifest(
            release=release,
            build="build-" + release,
            spec_checksum=TestReleaseDeltaBuilder.CHECKSUM,
            delivers=delivers,
            later=[TextEntry(key=key, value=value) for key, value in (later or {}).items()],
        )

    def _build(
        self,
        current: ReleaseManifest,
        previous: Optional[ReleaseManifest],
        current_texts: Optional[Dict[str, str]] = None,
        previous_texts: Optional[Dict[str, str]] = None,
    ) -> ReleaseDelta:
        return ReleaseDeltaBuilder().build(current, previous, current_texts or {}, previous_texts or {})

    def test_the_first_release_adds_everything_it_delivers(self) -> None:
        current = self._manifest("r1", ["UC-F1-02", "UC-F1-01"])
        delta = self._build(current, None, {"UC-F1-01": "a", "UC-F1-02": "b"})
        assert delta.release == "r1"
        assert delta.previous is None
        assert delta.added == ["UC-F1-01", "UC-F1-02"]
        assert delta.changed == []
        assert delta.unchanged == []

    def test_added_is_what_is_delivered_now_and_not_before(self) -> None:
        previous = self._manifest("r1", ["UC-F1-01", "UC-F1-02"])
        current = self._manifest("r2", ["UC-F1-01", "UC-F1-02", "UC-F1-03", "UC-F1-04"])
        texts = {"UC-F1-01": "a", "UC-F1-02": "b", "UC-F1-03": "c", "UC-F1-04": "d"}
        delta = self._build(current, previous, texts, texts)
        assert delta.added == ["UC-F1-03", "UC-F1-04"]

    def test_previous_is_the_release_of_the_previous_manifest(self) -> None:
        previous = self._manifest("r1", ["UC-F1-01"])
        current = self._manifest("r2", ["UC-F1-01"])
        delta = self._build(current, previous, {"UC-F1-01": "a"}, {"UC-F1-01": "a"})
        assert delta.release == "r2"
        assert delta.previous == "r1"

    def test_an_id_with_the_same_text_is_unchanged(self) -> None:
        previous = self._manifest("r1", ["UC-F1-01"])
        current = self._manifest("r2", ["UC-F1-01"])
        delta = self._build(current, previous, {"UC-F1-01": "same"}, {"UC-F1-01": "same"})
        assert delta.unchanged == ["UC-F1-01"]
        assert delta.changed == []
        assert delta.added == []

    def test_an_id_with_another_text_is_changed(self) -> None:
        previous = self._manifest("r1", ["UC-F1-01"])
        current = self._manifest("r2", ["UC-F1-01"])
        delta = self._build(current, previous, {"UC-F1-01": "new"}, {"UC-F1-01": "old"})
        assert delta.changed == ["UC-F1-01"]
        assert delta.unchanged == []

    def test_a_text_that_differs_only_by_line_endings_is_unchanged(self) -> None:
        previous = self._manifest("r1", ["UC-F1-01"])
        current = self._manifest("r2", ["UC-F1-01"])
        delta = self._build(current, previous, {"UC-F1-01": "a\nb\n"}, {"UC-F1-01": "a\r\nb\r\n"})
        assert delta.unchanged == ["UC-F1-01"]
        assert delta.changed == []

    @pytest.mark.parametrize(
        ("current_texts", "previous_texts"),
        [
            ({}, {"UC-F1-01": "a"}),
            ({"UC-F1-01": "a"}, {}),
            ({}, {}),
        ],
    )
    def test_an_id_missing_from_either_text_map_is_changed(
        self, current_texts: Dict[str, str], previous_texts: Dict[str, str]
    ) -> None:
        previous = self._manifest("r1", ["UC-F1-01"])
        current = self._manifest("r2", ["UC-F1-01"])
        delta = self._build(current, previous, current_texts, previous_texts)
        assert delta.changed == ["UC-F1-01"]
        assert delta.unchanged == []

    def test_an_id_of_later_is_not_yet_delivered_and_never_compiled(self) -> None:
        previous = self._manifest("r1", ["UC-F1-01"])
        current = self._manifest("r2", ["UC-F1-01", "UC-F1-02"], {"UC-F1-09": "r3", "UC-F1-08": "r3"})
        texts = {"UC-F1-01": "a", "UC-F1-02": "b", "UC-F1-08": "c", "UC-F1-09": "d"}
        delta = self._build(current, previous, texts, texts)
        assert delta.not_yet_delivered == ["UC-F1-08", "UC-F1-09"]
        assert "UC-F1-08" not in delta.to_compile
        assert "UC-F1-09" not in delta.to_compile
        assert delta.to_compile == ["UC-F1-02"]

    def test_an_id_the_current_manifest_does_not_list_is_in_no_list(self) -> None:
        previous = self._manifest("r1", ["UC-F1-01", "UC-F1-07"])
        current = self._manifest("r2", ["UC-F1-01"])
        texts = {"UC-F1-01": "a", "UC-F1-07": "z"}
        delta = self._build(current, previous, texts, texts)
        for ids in (delta.added, delta.changed, delta.unchanged, delta.not_yet_delivered, delta.to_compile):
            assert "UC-F1-07" not in ids

    def test_the_lists_are_sorted_whatever_the_order_of_the_manifests(self) -> None:
        previous = self._manifest("r1", ["UC-F1-05", "UC-F1-01", "UC-F1-03", "UC-F1-02"])
        current = self._manifest(
            "r2",
            ["UC-F1-09", "UC-F1-05", "UC-F1-03", "UC-F1-01", "UC-F1-02", "UC-F1-08"],
            {"UC-F1-12": "r3", "UC-F1-11": "r3"},
        )
        current_texts = {"UC-F1-01": "x", "UC-F1-05": "x", "UC-F1-03": "same", "UC-F1-02": "same"}
        previous_texts = {"UC-F1-01": "y", "UC-F1-05": "y", "UC-F1-03": "same", "UC-F1-02": "same"}
        delta = self._build(current, previous, current_texts, previous_texts)
        assert delta.added == ["UC-F1-08", "UC-F1-09"]
        assert delta.changed == ["UC-F1-01", "UC-F1-05"]
        assert delta.unchanged == ["UC-F1-02", "UC-F1-03"]
        assert delta.not_yet_delivered == ["UC-F1-11", "UC-F1-12"]
        assert delta.to_compile == ["UC-F1-01", "UC-F1-05", "UC-F1-08", "UC-F1-09"]
