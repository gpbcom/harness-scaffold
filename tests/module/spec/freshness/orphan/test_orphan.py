from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Sequence

import pytest

from hscaffold.model.module.spec.freshness.enums import FreshnessCheck, FreshnessProblem, FreshnessStatus
from hscaffold.model.module.spec.freshness.finding.finding import FreshnessFinding
from hscaffold.module.spec.freshness.orphan.orphan import OrphanFinder


class TestOrphanFinder:
    MOCKUPS = "design/mockups"
    SCREENSHOTS = "design/captures"

    def _write(self, root: Path, *paths: str) -> None:
        for path in paths:
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.encode("utf-8"))

    def _find(self, root: Path, expected: Sequence[str] = ()) -> List[FreshnessFinding]:
        return OrphanFinder(root).find(self.MOCKUPS, self.SCREENSHOTS, expected)

    def _snapshot(self, root: Path) -> Dict[str, Optional[bytes]]:
        return {
            path.relative_to(root).as_posix(): path.read_bytes() if path.is_file() else None for path in root.rglob("*")
        }

    @pytest.mark.parametrize(
        "path",
        [
            "design/mockups/f10/states/S-F10-01-empty-desktop.html",
            "design/mockups/f10/states/U1/S-F10-01-empty-desktop.html",
            "design/mockups/t02/states/U2/older/S-F2-03-error-phone.html",
        ],
    )
    def test_a_mock_up_that_no_declared_state_calls_for_is_noted_as_orphaned(self, tmp_path: Path, path: str) -> None:
        self._write(tmp_path, path)

        findings = self._find(tmp_path)

        assert findings == [
            FreshnessFinding(
                status=FreshnessStatus.NOTE,
                check=FreshnessCheck.MOCKUP,
                problem=FreshnessProblem.ORPHANED,
                path=path,
                message=f"The mock-up {path} matches no declared screen, state or device.",
            )
        ]

    @pytest.mark.parametrize(
        "path",
        [
            "design/captures/S-F10-01-empty-desktop-light.png",
            "design/captures/f10/U1/S-F10-01-empty-desktop-dark.png",
        ],
    )
    def test_a_screenshot_that_no_declared_state_calls_for_is_noted_as_orphaned(
        self, tmp_path: Path, path: str
    ) -> None:
        self._write(tmp_path, path)

        findings = self._find(tmp_path)

        assert findings == [
            FreshnessFinding(
                status=FreshnessStatus.NOTE,
                check=FreshnessCheck.SCREENSHOT,
                problem=FreshnessProblem.ORPHANED,
                path=path,
                message=f"The screenshot {path} matches no declared screen, state, device or theme.",
            )
        ]

    def test_an_expected_mock_up_and_screenshot_give_no_finding(self, tmp_path: Path) -> None:
        expected = [
            "design/mockups/f10/states/U1/S-F10-01-empty-desktop.html",
            "design/captures/f10/S-F10-01-empty-desktop-light.png",
        ]
        self._write(tmp_path, *expected)

        assert self._find(tmp_path, expected) == []

    def test_only_the_files_left_out_of_the_expected_ones_are_reported(self, tmp_path: Path) -> None:
        kept = "design/mockups/f10/states/S-F10-01-empty-desktop.html"
        orphaned = "design/mockups/f10/states/S-F10-01-gone-desktop.html"
        self._write(tmp_path, kept, orphaned)

        findings = self._find(tmp_path, [kept])

        assert [finding.path for finding in findings] == [orphaned]

    @pytest.mark.parametrize(
        "path",
        [
            "design/mockups/f10/states/.S-F10-01-empty-desktop.html",
            "design/captures/f10/.S-F10-01-empty-desktop-light.png",
            "design/mockups/f10/states/notes.md",
            "design/captures/f10/manifest.json",
            "design/mockups/f10/states/S-F10-01-empty-desktop.png",
            "design/captures/f10/S-F10-01-empty-desktop.html",
            "design/mockups/f10/index.html",
        ],
    )
    def test_a_staging_file_and_a_file_of_no_drawing_are_left_out(self, tmp_path: Path, path: str) -> None:
        self._write(tmp_path, path)

        assert self._find(tmp_path) == []

    @pytest.mark.parametrize(
        "present",
        [
            [],
            ["design/mockups/f10/index.md"],
            ["design/captures/manifest.json"],
        ],
    )
    def test_a_missing_folder_gives_no_finding(self, tmp_path: Path, present: List[str]) -> None:
        self._write(tmp_path, *present)

        assert self._find(tmp_path) == []

    def test_the_findings_of_both_folders_are_sorted_by_their_slash_separated_paths(self, tmp_path: Path) -> None:
        paths = [
            "design/mockups/t02/states/S-F2-01-empty-desktop.html",
            "design/mockups/f10/states/U1/S-F10-01-empty-desktop.html",
            "design/mockups/f10/states/S-F10-02-empty-desktop.html",
            "design/captures/t02/S-F2-01-empty-desktop-light.png",
            "design/captures/f10/S-F10-01-empty-desktop-light.png",
        ]
        self._write(tmp_path, *paths)

        findings = self._find(tmp_path)

        assert [finding.path for finding in findings] == sorted(paths)

    def test_finding_the_orphans_writes_nothing(self, tmp_path: Path) -> None:
        self._write(
            tmp_path,
            "design/mockups/f10/states/S-F10-01-empty-desktop.html",
            "design/mockups/f10/states/.S-F10-01-full-desktop.html",
            "design/captures/f10/S-F10-01-empty-desktop-light.png",
        )
        before = self._snapshot(tmp_path)

        self._find(tmp_path)

        assert self._snapshot(tmp_path) == before
