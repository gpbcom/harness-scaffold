"""``ticket_tree.py refresh --merged <file>`` takes a hand-merged file a replayed commit conflicts on (TKT-25, L-114).

Before it, ``refresh --push`` refused T3.25's pull request #381, whose one commit conflicted with ``develop`` on
``src/hscaffold/conf/README.md``, and told the person to merge it by hand and run again: running again replayed the same
commit onto the same base, and the branch may hold no merge commit, so it refused forever.

On 2026-12-21, T3.10's ``refresh --push --merged`` of #421 took README copies written before ``develop`` gained other
tickets' lines in them, and pushed a commit that deleted T8.04's ``qa doctor`` section and T8.03's rows with no warning
(L-145): a copy that drops a line ``develop`` added is now refused, with nothing changed.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

from tests.harness.ticket_tree.helpers import SHARED_BRANCH, TICKET, fake_gh, git, run, run_json
from tests.harness.ticket_tree.refresh.helpers import (
    SHARED_FILE,
    TICKET_COMMIT_SUBJECT,
    commit_ticket_work,
    develop_moves,
    snapshot,
    tickets_at_work,
)

OWN_BRANCH = f"feature/{TICKET}"
OTHER_FILE = "other.txt"
TICKETS_VERSION = "ONE\ntwo\nthree\n"
DEVELOPS_VERSION = "uno\ntwo\nthree\n"
HAND_MERGED = "uno and ONE\ntwo\nthree\n"
DEVELOP_ADDS = "| qa doctor | UC-8 |"
DEVELOPS_VERSION_WITH_A_ROW = f"uno\ntwo\nthree\n{DEVELOP_ADDS}\n"
STALE_HAND_MERGED = HAND_MERGED
KEPT_HAND_MERGED = f"{HAND_MERGED}{DEVELOP_ADDS}\n"


def conflicting_main(tmp_path: Path, files: Dict[str, Tuple[str, str]]) -> Path:
    """Return a main checkout whose ticket commit and develop changed each of ``files`` (ticket's, develop's) apart."""
    main, _ = tickets_at_work(tmp_path, {name: "base\n" for name in files if name != SHARED_FILE})
    commit_ticket_work(main, {name: ours for name, (ours, _) in files.items()})
    develop_moves(tmp_path, {name: theirs for name, (_, theirs) in files.items()})
    git(main, "fetch", "-q", "origin")
    return main


def published_conflicting_home(tmp_path: Path) -> Tuple[Path, str]:
    """Return a ticket's own home on ``feature/<ID>``, pushed, whose one commit conflicts with develop, and its head."""
    main, _ = tickets_at_work(tmp_path)
    home = main.parent / f"{main.name}-tickets" / TICKET
    git(main, "worktree", "add", "-q", "-b", OWN_BRANCH, str(home), "origin/develop")
    commit_ticket_work(home, {SHARED_FILE: TICKETS_VERSION})
    git(home, "push", "-q", "-u", "origin", OWN_BRANCH)
    develop_moves(tmp_path, {SHARED_FILE: DEVELOPS_VERSION})
    git(home, "fetch", "-q", "origin")
    return home, git(home, "rev-parse", "HEAD")


class TestTicketTreeRefreshMerged:
    def test_a_conflict_on_a_file_not_generated_refuses_and_says_how_to_merge_it(self, tmp_path: Path) -> None:
        main = conflicting_main(tmp_path, {SHARED_FILE: (TICKETS_VERSION, DEVELOPS_VERSION)})
        before = snapshot(main)
        result = run(main, "refresh")
        assert result.returncode == 1
        assert f"--merged {SHARED_FILE}" in result.stderr
        assert "git show origin/develop:<file>" in result.stderr
        assert "Nothing was changed." in result.stderr
        assert snapshot(main) == before

    def test_the_hand_merged_file_lands_in_the_rebuilt_commit_with_no_merge_commit(self, tmp_path: Path) -> None:
        main = conflicting_main(tmp_path, {SHARED_FILE: (TICKETS_VERSION, DEVELOPS_VERSION)})
        (main / SHARED_FILE).write_text(HAND_MERGED, encoding="utf-8")
        result = run_json(main, "refresh", "--merged", SHARED_FILE)
        assert result["moved"] is True
        assert git(main, "show", f"HEAD:{SHARED_FILE}") == HAND_MERGED.rstrip("\n")
        assert git(main, "rev-parse", "HEAD~1") == git(main, "rev-parse", "origin/develop")
        assert git(main, "log", "--format=%s", f"origin/develop..{SHARED_BRANCH}") == TICKET_COMMIT_SUBJECT
        assert git(main, "rev-list", "--merges", f"origin/develop..{SHARED_BRANCH}") == ""
        assert SHARED_FILE not in git(main, "status", "--porcelain", "--untracked-files=all")
        assert (main / "a.txt").read_text(encoding="utf-8") == "A\nb\nc\n"
        assert (main / "mine.txt").is_file()
        assert run_json(main, "refresh", "--merged", SHARED_FILE)["moved"] is False

    def test_a_conflicting_file_not_named_merged_is_still_refused_and_nothing_changes(self, tmp_path: Path) -> None:
        main = conflicting_main(
            tmp_path,
            {SHARED_FILE: (TICKETS_VERSION, DEVELOPS_VERSION), OTHER_FILE: ("ticket's\n", "develop's\n")},
        )
        (main / SHARED_FILE).write_text(HAND_MERGED, encoding="utf-8")
        before = snapshot(main)
        result = run(main, "refresh", "--merged", SHARED_FILE)
        assert result.returncode == 1
        assert f"--merged {OTHER_FILE} --merged {SHARED_FILE}" in result.stderr
        assert snapshot(main) == before
        assert (main / SHARED_FILE).read_text(encoding="utf-8") == HAND_MERGED

    def test_a_file_named_merged_with_conflict_markers_is_refused_and_nothing_changes(self, tmp_path: Path) -> None:
        main = conflicting_main(tmp_path, {SHARED_FILE: (TICKETS_VERSION, DEVELOPS_VERSION)})
        (main / SHARED_FILE).write_text("<<<<<<< ours\nONE\n=======\nuno\n>>>>>>> theirs\n", encoding="utf-8")
        before = snapshot(main)
        result = run(main, "refresh", "--merged", SHARED_FILE)
        assert result.returncode == 1
        assert "conflict marker" in result.stderr
        assert snapshot(main) == before

    def test_a_published_home_is_rebuilt_with_the_hand_merged_file_and_pushed(self, tmp_path: Path) -> None:
        home, published = published_conflicting_home(tmp_path)
        env = fake_gh(tmp_path / "bin", open_pull_request=True, api_fails=False)
        refused = run(home, "refresh", "--push", env=env)
        assert refused.returncode == 1
        assert git(tmp_path / "remote.git", "rev-parse", OWN_BRANCH) == published
        (home / SHARED_FILE).write_text(HAND_MERGED, encoding="utf-8")
        result = run(home, "refresh", "--push", "--merged", SHARED_FILE, env=env)
        assert result.returncode == 0, result.stderr
        head = git(home, "rev-parse", "HEAD")
        assert git(tmp_path / "remote.git", "rev-parse", OWN_BRANCH) == head
        assert git(home, "show", f"HEAD:{SHARED_FILE}") == HAND_MERGED.rstrip("\n")
        assert git(home, "log", "--format=%s", f"origin/develop..{OWN_BRANCH}") == TICKET_COMMIT_SUBJECT
        assert git(home, "rev-list", "--merges", f"origin/develop..{OWN_BRANCH}") == ""

    def test_a_hand_merged_copy_that_drops_a_line_develop_added_is_refused_and_nothing_changes(
        self, tmp_path: Path
    ) -> None:
        main = conflicting_main(tmp_path, {SHARED_FILE: (TICKETS_VERSION, DEVELOPS_VERSION_WITH_A_ROW)})
        (main / SHARED_FILE).write_text(STALE_HAND_MERGED, encoding="utf-8")
        before = snapshot(main)
        result = run(main, "refresh", "--merged", SHARED_FILE)
        assert result.returncode == 1
        assert f"{SHARED_FILE} is named --merged" in result.stderr
        assert repr(DEVELOP_ADDS) in result.stderr
        assert "Merge them into it" in result.stderr
        assert "Nothing was changed." in result.stderr
        assert snapshot(main) == before
        assert (main / SHARED_FILE).read_text(encoding="utf-8") == STALE_HAND_MERGED

    def test_a_hand_merged_copy_that_keeps_the_lines_develop_added_lands_in_the_rebuilt_commit(
        self, tmp_path: Path
    ) -> None:
        main = conflicting_main(tmp_path, {SHARED_FILE: (TICKETS_VERSION, DEVELOPS_VERSION_WITH_A_ROW)})
        (main / SHARED_FILE).write_text(KEPT_HAND_MERGED, encoding="utf-8")
        result = run_json(main, "refresh", "--merged", SHARED_FILE)
        assert result["moved"] is True
        assert git(main, "show", f"HEAD:{SHARED_FILE}") == KEPT_HAND_MERGED.rstrip("\n")
        assert git(main, "rev-parse", "HEAD~1") == git(main, "rev-parse", "origin/develop")
