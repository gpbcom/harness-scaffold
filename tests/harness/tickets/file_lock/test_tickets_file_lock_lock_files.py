"""A manifest changes its lock file, whether or not the plan names it: the file lock counts it (TKT-16, LV-P0-02).

In P0, T0.09, T0.10 and T0.12 each added a shared library and ran at once: the shared checkout's ``uv.lock`` held the
three packages, no ticket could commit it as it was, and each stopped on blocking review findings about it.
"""

from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from tests.harness.tickets.file_lock.helpers import HELM, PACKS, make_file_lock_repo, write_plan_with_files
from tests.harness.tickets.helpers import APPROVED, lines, open_ticket, run

UV_LOCK = "uv.lock"
PNPM_LOCK = "pnpm-lock.yaml"


class TestTicketsFileLockLockFiles:
    @pytest.mark.parametrize(
        ("theirs", "mine", "lock"),
        [
            (["backend/shared/outbox/pyproject.toml"], [UV_LOCK], UV_LOCK),
            (["backend/shared/outbox/pyproject.toml"], ["backend/sales/pyproject.toml"], UV_LOCK),
            (["backend/shared/outbox/"], ["pyproject.toml"], UV_LOCK),
            (["frontend/packages/ui/package.json"], [PNPM_LOCK], PNPM_LOCK),
            (["frontend/portals/customer/"], ["frontend/backoffice/package.json"], PNPM_LOCK),
        ],
    )
    def test_a_plan_that_changes_a_manifest_holds_its_lock_file(
        self, tmp_path: Path, theirs: List[str], mine: List[str], lock: str
    ) -> None:
        main = make_file_lock_repo(tmp_path)
        write_plan_with_files(main, HELM, APPROVED, theirs)
        open_ticket(main, HELM)
        write_plan_with_files(main, PACKS, APPROVED, mine)
        result = run(main, "check", "--ticket", PACKS)
        assert result.returncode == 1
        assert any(f"changes {lock}" in line and "(file lock)" in line for line in lines(result)), result.stdout

    def test_a_manifest_the_open_ticket_already_changed_holds_its_lock_file(self, tmp_path: Path) -> None:
        main = make_file_lock_repo(tmp_path)
        write_plan_with_files(main, HELM, APPROVED, ["infra/helm/Chart.yaml"])
        open_ticket(main, HELM, [f"docs/tickets/{HELM}/", "backend/shared/outbox/pyproject.toml"])
        write_plan_with_files(main, PACKS, APPROVED, ["backend/sales/pyproject.toml"])
        result = run(main, "check", "--ticket", PACKS)
        assert result.returncode == 1
        assert UV_LOCK in result.stdout

    def test_a_python_manifest_and_a_front_end_manifest_do_not_hold_each_other(self, tmp_path: Path) -> None:
        main = make_file_lock_repo(tmp_path)
        write_plan_with_files(main, HELM, APPROVED, ["backend/shared/outbox/pyproject.toml"])
        open_ticket(main, HELM)
        write_plan_with_files(main, PACKS, APPROVED, ["frontend/backoffice/package.json"])
        result = run(main, "check", "--ticket", PACKS)
        assert result.returncode == 0, result.stdout

    def test_next_never_starts_two_tickets_that_change_one_lock_file(self, tmp_path: Path) -> None:
        main = make_file_lock_repo(tmp_path)
        write_plan_with_files(main, HELM, APPROVED, ["backend/shared/outbox/pyproject.toml"])
        write_plan_with_files(main, PACKS, APPROVED, ["backend/shared/context/pyproject.toml"])
        result = run(main, "next", HELM, PACKS)
        assert len(lines(result)) == 1
        assert UV_LOCK in result.stderr
