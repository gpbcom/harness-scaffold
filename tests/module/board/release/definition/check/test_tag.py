from __future__ import annotations

from typing import List

import pytest

from tests.module.board.release.definition.check.helpers import a_row, findings_of


class TestReleaseTagCheck:
    @pytest.mark.parametrize(
        ("version", "tags", "last"),
        [
            ("1.1.0", ["v1.2.0"], "v1.2.0"),
            ("1.9.0", ["v1.9.1", "v1.10.0"], "v1.10.0"),
            ("0.1.0", ["latest", "v1.0.0"], "v1.0.0"),
        ],
    )
    def test_an_untagged_version_at_or_below_the_last_tag_is_named(
        self, version: str, tags: List[str], last: str
    ) -> None:
        findings = findings_of([a_row(line=4, version=version)], tags=tags)

        assert [finding.line for finding in findings] == [4]
        assert version in findings[0].message
        assert last in findings[0].message

    @pytest.mark.parametrize(
        ("version", "tags"),
        [
            ("1.0.0", ["v1.0.0"]),
            ("1.0.0", ["v1.0.0", "v2.0.0"]),
            ("2.0.0", ["v1.0.0"]),
            ("0.1.0", []),
            ("0.1.0", ["1.0.0", "latest"]),
        ],
    )
    def test_a_tagged_or_higher_version_gives_no_finding(self, version: str, tags: List[str]) -> None:
        assert findings_of([a_row(version=version)], tags=tags) == []
