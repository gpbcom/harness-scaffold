"""A ticket whose only conflicts with develop are READMEs gets their merge to finish, and then follows (L-126, TKT-16).

On 2026-12-19, T3.13's merge stopped T3.35 and T3.26 at their gate: ``prepare`` refused to move their own worktrees
because ``src/hscaffold/command/README.md`` and two other READMEs conflicted with develop, on the sentence of the
graph's most connected nodes and on lines both added beside one both changed. The person merged them by hand.
"""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# First-party imports
from tests.harness.ticket_tree.helpers import OTHER, git, run, run_json
from tests.harness.ticket_tree.readme.helpers import (
    BASE,
    DEVELOP_README,
    HARNESS_FIX,
    MERGED_README,
    README,
    TICKET_README,
    develop_moves,
    own_home,
    second_ticket_at_work,
    ticket_at_work,
)

README_CONFLICT = 3


class TestFollowDevelopReadmes:
    def test_a_readme_both_changed_gets_its_merge_with_markers_and_nothing_moves(self, tmp_path: Path) -> None:
        main = ticket_at_work(tmp_path)
        before = git(main, "rev-parse", "HEAD")
        develop_moves(tmp_path, {README: DEVELOP_README})
        result = run(main, "follow-develop", "--mark-readmes")
        assert result.returncode == README_CONFLICT, result.stderr
        assert json.loads(result.stdout)["readmes"] == [README]
        assert f"--resolved {README}" in result.stderr
        assert git(main, "rev-parse", "HEAD") == before
        marked = (main / README).read_text(encoding="utf-8")
        assert "<<<<<<< ticket\n" in marked
        assert ">>>>>>> develop\n" in marked
        assert "| spec impact | UC-10 |" in marked
        assert "| status-line | REQ-6 |" in marked
        assert not (main / HARNESS_FIX).exists()

    def test_once_merged_the_readme_named_resolved_follows_develop(self, tmp_path: Path) -> None:
        main = ticket_at_work(tmp_path)
        target = develop_moves(tmp_path, {README: DEVELOP_README})
        assert run(main, "follow-develop", "--mark-readmes").returncode == README_CONFLICT
        (main / README).write_text(MERGED_README, encoding="utf-8")
        result = run_json(main, "follow-develop", "--mark-readmes", "--resolved", README)
        assert result["moved"] is True
        assert result["kept"] == [README]
        assert git(main, "rev-parse", "HEAD") == target
        assert (main / README).read_text(encoding="utf-8") == MERGED_README
        assert (main / HARNESS_FIX).read_text(encoding="utf-8") == "fixed\n"

    def test_marking_again_leaves_the_markers_as_they_are(self, tmp_path: Path) -> None:
        main = ticket_at_work(tmp_path)
        develop_moves(tmp_path, {README: DEVELOP_README})
        assert run(main, "follow-develop", "--mark-readmes").returncode == README_CONFLICT
        marked = (main / README).read_text(encoding="utf-8")
        again = run(main, "follow-develop", "--mark-readmes")
        assert again.returncode == README_CONFLICT
        assert json.loads(again.stdout)["readmes"] == [README]
        assert (main / README).read_text(encoding="utf-8") == marked

    def test_a_conflict_in_another_file_still_changes_nothing(self, tmp_path: Path) -> None:
        main = ticket_at_work(tmp_path, {"a.txt": "A\nb\nc\n"})
        before = git(main, "rev-parse", "HEAD")
        develop_moves(tmp_path, {README: DEVELOP_README, "a.txt": "X\nb\nc\n"})
        result = run(main, "follow-develop", "--mark-readmes")
        assert result.returncode == 1
        assert "a.txt" in result.stderr
        assert git(main, "rev-parse", "HEAD") == before
        assert (main / README).read_text(encoding="utf-8") == TICKET_README
        assert not (main / HARNESS_FIX).exists()

    def test_without_the_option_a_readme_conflict_still_stops(self, tmp_path: Path) -> None:
        main = ticket_at_work(tmp_path)
        develop_moves(tmp_path, {README: DEVELOP_README})
        result = run(main, "follow-develop")
        assert result.returncode == 1
        assert README in result.stderr
        assert (main / README).read_text(encoding="utf-8") == TICKET_README

    def test_lines_both_sides_only_added_merge_by_themselves(self, tmp_path: Path) -> None:
        main = ticket_at_work(tmp_path)
        mine = BASE.replace("| init | UC-1 |\n", "| init | UC-1 |\n| mine | UC-2 |\n")
        (main / README).write_text(mine, encoding="utf-8")
        develop_moves(tmp_path, {README: BASE.replace("| init | UC-1 |\n", "| init | UC-1 |\n| theirs | UC-3 |\n")})
        result = run_json(main, "follow-develop", "--mark-readmes")
        assert result["moved"] is True
        assert "| init | UC-1 |\n| theirs | UC-3 |\n| mine | UC-2 |\n" in (main / README).read_text(encoding="utf-8")

    def test_prepare_of_an_own_worktree_marks_its_readmes_then_follows_once_they_are_merged(
        self, tmp_path: Path
    ) -> None:
        main = second_ticket_at_work(tmp_path)
        home = own_home(main)
        before = git(home, "rev-parse", "HEAD")
        target = develop_moves(tmp_path, {README: DEVELOP_README})
        assert run(main, "prepare", "--brief", ticket=OTHER).returncode == 1
        marked = run(main, "prepare", "--brief", "--mark-readmes", ticket=OTHER)
        assert marked.returncode == README_CONFLICT, marked.stderr
        printed = json.loads(marked.stdout)
        assert (printed["readmes"], printed["home"]) == ([README], str(home))
        assert git(home, "rev-parse", "HEAD") == before
        assert "<<<<<<< ticket\n" in (home / README).read_text(encoding="utf-8")
        (home / README).write_text(MERGED_README, encoding="utf-8")
        followed = run(main, "follow-develop", "--resolved", README, ticket=OTHER)
        assert followed.returncode == 0, followed.stderr
        prepared = run(main, "prepare", "--brief", "--mark-readmes", ticket=OTHER)
        assert prepared.returncode == 0, prepared.stderr
        assert json.loads(prepared.stdout)["home"] == str(home)
        assert git(home, "rev-parse", "HEAD") == target
        assert (home / README).read_text(encoding="utf-8") == MERGED_README
