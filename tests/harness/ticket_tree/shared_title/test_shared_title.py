"""The shared pull request lists every ticket committed on ``feature/tickets``, an icon in a subject or not (TKT-23).

T9.05's commit read ``🎫 T9.05: Install scripts``, from the icon its ``TICKET.md`` heading took: the shared pull request
#463 kept the title ``Tickets T8.05, T5.09`` and ``tickets.py watch`` printed ``CAN START T9.05`` (L-155).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from bootstrap_harness.tickets.tree.finish.ticket_finisher import TicketFinisher
from bootstrap_harness.tickets.tree.finish.ticket_publisher import TicketPublisher
from tests.harness.ticket_tree.helpers import (
    OTHER,
    SHARED_BRANCH,
    TICKET,
    TICKET_FOLDER,
    fake_gh,
    gh_calls,
    git,
    make_repo,
    run,
    run_json,
    worker_writes,
)

EARLIER = "T8.05"
EARLIER_SUBJECT = f"{EARLIER}: Deterministic verdicts"
ICON_SUBJECT = f"🎫 {OTHER}: Install scripts"


def a_shared_branch(tmp_path: Path) -> Path:
    """Return a checkout whose published ``feature/tickets`` holds a plain commit and a commit with an icon."""
    main = make_repo(tmp_path)
    remote = tmp_path / "remote.git"
    git(tmp_path, "init", "--bare", "-b", "develop", str(remote))
    git(main, "remote", "add", "origin", str(remote))
    git(main, "push", "origin", "develop")
    git(main, "checkout", "-b", SHARED_BRANCH)
    git(main, "commit", "--allow-empty", "-m", EARLIER_SUBJECT)
    git(main, "commit", "--allow-empty", "-m", ICON_SUBJECT)
    git(main, "push", "--set-upstream", "origin", SHARED_BRANCH)
    return main


class TestSharedTitle:
    def test_a_commit_whose_subject_starts_with_an_icon_is_its_ticket_s(self, tmp_path: Path) -> None:
        main = a_shared_branch(tmp_path)
        found = TicketPublisher([]).tickets_on_branch(main)
        assert found == [(EARLIER, EARLIER_SUBJECT), (OTHER, f"{OTHER}: Install scripts")]

    @pytest.mark.parametrize(
        ("heading", "expected"),
        [
            (f"# 🎫 {TICKET}: Smoke ticket", f"{TICKET}: Smoke ticket"),
            (f"# {TICKET}: Smoke ticket", f"{TICKET}: Smoke ticket"),
            ("# 🎫 Smoke ticket", "🎫 Smoke ticket"),
        ],
    )
    def test_the_commit_title_leaves_the_icon_of_the_heading_out(
        self, tmp_path: Path, heading: str, expected: str
    ) -> None:
        main = make_repo(tmp_path)
        (main / TICKET_FOLDER / "TICKET.md").write_text(f"{heading}\n", encoding="utf-8")
        assert TicketFinisher([])._ticket_title(main, TICKET) == expected

    def test_finish_titles_the_open_shared_pull_request_with_every_ticket_committed(self, tmp_path: Path) -> None:
        main = a_shared_branch(tmp_path)
        (main / TICKET_FOLDER / "TICKET.md").write_text(f"# 🎫 {TICKET}: Smoke ticket\n", encoding="utf-8")
        run_json(main, "prepare")
        assert git(main, "branch", "--show-current") == SHARED_BRANCH
        worker_writes(main, "w1", "K01", {"src/new.py": "x = 1\n"})
        run_json(main, "integrate", "--task", "K01")
        bin_folder = tmp_path / "bin"
        result = run(main, "finish", env=fake_gh(bin_folder, open_pull_request=True, api_fails=False))
        assert result.returncode == 0, result.stderr
        assert git(main, "log", "-1", "--format=%s", SHARED_BRANCH) == f"{TICKET}: Smoke ticket"
        patch = [call for call in gh_calls(bin_folder) if call[:3] == ["api", "-X", "PATCH"]]
        assert patch
        assert f"title=Tickets {EARLIER}, {OTHER}, {TICKET}" in patch[0]
        body = next(part for part in patch[0] if part.startswith("body="))
        for subject in (EARLIER_SUBJECT, f"{OTHER}: Install scripts", f"{TICKET}: Smoke ticket"):
            assert subject in body
