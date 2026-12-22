from __future__ import annotations

from typing import List, Optional, Tuple

import pytest

from hscaffold.module.board.release.exception import SEReleaseVersionRefused
from hscaffold.module.board.release.version.version import ReleaseVersions


class TestReleaseVersions:
    def test_the_first_version_and_the_tag_prefix(self) -> None:
        assert ReleaseVersions.FIRST_VERSION == "0.1.0"
        assert ReleaseVersions.TAG_PREFIX == "v"

    @pytest.mark.parametrize(
        ("text", "expected"),
        [("1.2.3", (1, 2, 3)), ("0.1.0", (0, 1, 0)), ("10.20.30", (10, 20, 30))],
    )
    def test_a_version_is_parsed(self, text: str, expected: Tuple[int, int, int]) -> None:
        assert ReleaseVersions().parse(text) == expected

    @pytest.mark.parametrize("text", ["v1.2.3", "1.2", "1.2.3.4", "1.2.x", "", "1..3", "-1.2.3", "1.2.3-rc1"])
    def test_a_malformed_version_is_refused(self, text: str) -> None:
        with pytest.raises(SEReleaseVersionRefused):
            ReleaseVersions().parse(text)

    @pytest.mark.parametrize(
        ("tags", "expected"),
        [
            (["v1.9.0", "v1.10.0"], "v1.10.0"),
            (["v1.2.4", "v1.2.10", "v1.2.9"], "v1.2.10"),
            (["latest", "v0.1.0", "1.5.0", "v2", "v1.0.0-rc1"], "v0.1.0"),
            (["latest", "1.5.0"], None),
            ([], None),
        ],
    )
    def test_the_last_tag_is_the_highest_in_numeric_order(self, tags: List[str], expected: Optional[str]) -> None:
        assert ReleaseVersions().last_tag(tags) == expected

    @pytest.mark.parametrize(
        ("tags", "expected"),
        [
            (["v1.2.4"], "1.3.0"),
            (["v1.2.4", "v1.1.0", "other"], "1.3.0"),
            (["v1.9.0", "v1.10.0"], "1.11.0"),
            (["v0.1.0"], "0.2.0"),
            ([], "0.1.0"),
            (["not-a-version"], "0.1.0"),
        ],
    )
    def test_no_version_gives_the_next_minor(self, tags: List[str], expected: str) -> None:
        assert ReleaseVersions().choose(None, tags) == expected

    @pytest.mark.parametrize(
        ("wanted", "tags"),
        [("1.2.5", ["v1.2.4"]), ("2.0.0", ["v1.2.4"]), ("1.10.0", ["v1.9.0"]), ("0.0.1", []), ("1.0.0", ["other"])],
    )
    def test_a_version_above_every_tag_is_kept(self, wanted: str, tags: List[str]) -> None:
        assert ReleaseVersions().choose(wanted, tags) == wanted

    def test_a_version_equal_to_a_tag_is_refused_naming_it(self) -> None:
        with pytest.raises(SEReleaseVersionRefused) as raised:
            ReleaseVersions().choose("1.2.4", ["v1.2.4", "v1.1.0"])

        assert "v1.2.4" in raised.value.cause

    def test_a_version_below_the_last_tag_is_refused_naming_it(self) -> None:
        with pytest.raises(SEReleaseVersionRefused) as raised:
            ReleaseVersions().choose("1.1.5", ["v1.2.4", "v1.1.0"])

        assert "v1.2.4" in raised.value.cause

    def test_a_version_below_a_tag_by_numeric_order_is_refused(self) -> None:
        with pytest.raises(SEReleaseVersionRefused):
            ReleaseVersions().choose("1.9.0", ["v1.10.0"])

    @pytest.mark.parametrize("wanted", ["v1.2.5", "1.2", "abc", ""])
    def test_a_malformed_wanted_version_is_refused(self, wanted: str) -> None:
        with pytest.raises(SEReleaseVersionRefused):
            ReleaseVersions().choose(wanted, ["v1.2.4"])
