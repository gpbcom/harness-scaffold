from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.signals.helpers import (
    MOCKED_SPEC,
    REAL_SPEC,
    a_check,
    a_commit,
    a_criterion,
    a_repository,
    kinds,
    signals_module,
)

VITEST = a_check("unit", "pnpm --filter ./frontend/backoffice exec vitest run")
PLAYWRIGHT = a_check("e2e", "pnpm --filter ./frontend/backoffice exec playwright test")
SPEC = "frontend/backoffice/e2e/home.spec.ts"
SCREEN = "frontend/backoffice/src/App.vue"


class TestSignals:
    def find(
        self,
        top: Path,
        base: str,
        commit: str,
        checks: List[JsonTypes.Object],
        criteria: List[Dict[str, str]],
    ) -> List[JsonTypes.Object]:
        return signals_module().find(top, base, commit, checks, criteria)

    def test_a_back_end_only_change_gives_no_signal(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {"backend/x/a.py": "a = 1\n"})
        commit = a_commit(tmp_path, {"backend/x/a.py": "a = 2\n"})
        found = self.find(tmp_path, base, commit, [a_check("unit", "pytest")], [a_criterion("AC1", "unit")])
        assert found == []

    def test_a_front_end_change_with_only_a_vitest_check_gives_no_full_flow(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {SCREEN: "a\n"})
        commit = a_commit(tmp_path, {SCREEN: "b\n"})
        found = self.find(tmp_path, base, commit, [VITEST], [])
        assert "no_full_flow" in kinds(found)

    def test_a_portal_change_without_a_passed_playwright_check_gives_no_full_flow(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {"frontend/portals/customer/src/a.ts": "export {};\n"})
        commit = a_commit(tmp_path, {"frontend/portals/customer/src/a.ts": "export const a = 1;\n"})
        failed = a_check("e2e", "playwright test", "failed")
        found = self.find(tmp_path, base, commit, [failed], [])
        assert "no_full_flow" in kinds(found)

    def test_a_front_end_change_whose_spec_uses_page_route_gives_mocks_only(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {SCREEN: "a\n"})
        commit = a_commit(tmp_path, {SCREEN: "b\n", SPEC: MOCKED_SPEC})
        found = self.find(tmp_path, base, commit, [PLAYWRIGHT], [])
        mocked = [signal for signal in found if signal["kind"] == "mocks_only"]
        assert len(mocked) == 1
        assert SPEC in mocked[0]["files"]

    def test_a_real_spec_and_a_passed_playwright_check_give_no_signal(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {SCREEN: "a\n", SPEC: REAL_SPEC})
        commit = a_commit(tmp_path, {SCREEN: "b\n"})
        found = self.find(tmp_path, base, commit, [PLAYWRIGHT], [a_criterion("AC1", "e2e")])
        assert found == []

    def test_a_criterion_whose_check_never_ran_gives_criteria_not_covered(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {"backend/x/a.py": "a = 1\n"})
        commit = a_commit(tmp_path, {"backend/x/a.py": "a = 2\n"})
        found = self.find(tmp_path, base, commit, [a_check("unit", "pytest")], [a_criterion("AC2", "acceptance")])
        assert kinds(found) == ["criteria_not_covered"]

    def test_the_files_of_each_signal_are_repository_relative_paths(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {SCREEN: "a\n"})
        commit = a_commit(tmp_path, {SCREEN: "b\n", SPEC: MOCKED_SPEC})
        found = self.find(tmp_path, base, commit, [VITEST], [])
        assert kinds(found) == ["mocks_only", "no_full_flow"]
        files = [path for signal in found for path in signal["files"]]
        assert files
        assert all(not Path(path).is_absolute() and (tmp_path / path).exists() for path in files)
