from __future__ import annotations

from pathlib import Path

from tests.ci.close_done.helpers import closed, phase_world, pull_request, run_close_done


class TestCloseDone:
    def test_a_merged_pull_request_closes_the_issues_github_links_to_it(self, tmp_path: Path) -> None:
        world = phase_world()
        pull_request(world, 900, closing=[100])
        after = run_close_done(tmp_path, world, "--pr", "900")
        assert after.result.returncode == 0, after.result.stderr
        assert after.state(100) == "CLOSED"
        assert after.state(101) == "OPEN"

    def test_the_closing_keywords_of_the_body_count_too(self, tmp_path: Path) -> None:
        world = phase_world()
        pull_request(world, 900, closing=[], body="Closes #100: T0.22: Playwright\nFixes #101")
        after = run_close_done(tmp_path, world, "--pr", "900")
        assert after.state(100) == "CLOSED"
        assert after.state(101) == "CLOSED"

    def test_a_pull_request_not_merged_closes_nothing(self, tmp_path: Path) -> None:
        world = phase_world()
        pull_request(world, 900, closing=[100], merged=False)
        after = run_close_done(tmp_path, world, "--pr", "900")
        assert after.result.returncode == 0, after.result.stderr
        assert not after.patches()

    def test_an_epic_stays_open_while_one_of_its_tickets_is(self, tmp_path: Path) -> None:
        world = phase_world()
        pull_request(world, 900, closing=[100])
        after = run_close_done(tmp_path, world, "--pr", "900")
        assert after.state(10) == "OPEN"
        assert after.state(1) == "OPEN"
        assert after.milestone(1) == "open"

    def test_the_last_ticket_closes_its_epic_its_phase_and_its_milestone(self, tmp_path: Path) -> None:
        world = phase_world()
        closed(world, 100)
        closed(world, 20)
        pull_request(world, 901, closing=[101])
        after = run_close_done(tmp_path, world, "--pr", "901")
        assert after.result.returncode == 0, after.result.stderr
        assert [after.state(n) for n in (101, 10, 1)] == ["CLOSED", "CLOSED", "CLOSED"]
        assert after.milestone(1) == "closed"
        assert after.milestone(2) == "open"

    def test_a_phase_with_an_open_epic_keeps_its_milestone_open(self, tmp_path: Path) -> None:
        world = phase_world()
        closed(world, 100)
        pull_request(world, 901, closing=[101])
        after = run_close_done(tmp_path, world, "--pr", "901")
        assert after.state(10) == "CLOSED"
        assert after.state(20) == "OPEN"
        assert after.state(1) == "OPEN"
        assert after.milestone(1) == "open"

    def test_a_repair_closes_what_finished_tickets_left_open(self, tmp_path: Path) -> None:
        world = phase_world()
        closed(world, 20)
        after = run_close_done(tmp_path, world, "--issue", "100", "--issue", "101")
        assert after.result.returncode == 0, after.result.stderr
        assert [after.state(n) for n in (100, 101, 10, 1)] == ["CLOSED"] * 4
        assert after.milestone(1) == "closed"

    def test_running_it_again_changes_nothing(self, tmp_path: Path) -> None:
        world = phase_world()
        closed(world, 20)
        first = run_close_done(tmp_path, world, "--issue", "100", "--issue", "101")
        again = run_close_done(tmp_path, first.world, "--issue", "100", "--issue", "101")
        assert again.result.returncode == 0, again.result.stderr
        assert not again.patches()

    def test_counts_that_lag_behind_the_closes_of_this_run_still_close_the_parents(self, tmp_path: Path) -> None:
        world = phase_world()
        world["lagging"] = True
        closed(world, 20)
        after = run_close_done(tmp_path, world, "--issue", "100", "--issue", "101")
        assert after.result.returncode == 0, after.result.stderr
        assert [after.state(n) for n in (100, 101, 10, 1)] == ["CLOSED"] * 4
        assert after.milestone(1) == "closed"

    def test_a_phase_checked_before_its_last_epic_closes_is_checked_again(self, tmp_path: Path) -> None:
        world = phase_world()
        world["lagging"] = True
        after = run_close_done(tmp_path, world, "--issue", "200", "--issue", "100", "--issue", "101")
        assert after.result.returncode == 0, after.result.stderr
        assert [after.state(n) for n in (10, 20, 1)] == ["CLOSED"] * 3
