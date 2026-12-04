from __future__ import annotations

from pathlib import Path

import pytest

from bootstrap_harness.reports.progress.live.session_processes import SessionProcesses
from tests.harness.tickets.helpers import a_session

SESSION = "0f1e2d3c-session"


def a_run(config: Path, session: str = SESSION) -> Path:
    run = config / "projects" / "-main" / session / "subagents" / "workflows" / "wf_probe"
    run.mkdir(parents=True)
    return run


class TestSessionProcesses:
    def test_without_a_sessions_folder_the_session_is_unknown(self, tmp_path: Path) -> None:
        assert SessionProcesses().run_alive(a_run(tmp_path)) is None

    @pytest.mark.parametrize("alive", [True, False], ids=["its process runs", "its process exited"])
    def test_a_run_lives_as_long_as_the_process_of_its_session(self, tmp_path: Path, alive: bool) -> None:
        run = a_run(tmp_path)
        a_session(tmp_path, SESSION, alive)
        assert SessionProcesses().run_alive(run) is alive

    def test_a_run_whose_session_never_registered_is_dead(self, tmp_path: Path) -> None:
        run = a_run(tmp_path, "another-session")
        a_session(tmp_path, SESSION, alive=True)
        assert SessionProcesses().run_alive(run) is False

    @pytest.mark.skipif(not Path("/proc/self/stat").is_file(), reason="needs Linux's /proc")
    def test_a_pid_given_again_to_another_process_is_not_the_session(self, tmp_path: Path) -> None:
        run = a_run(tmp_path)
        a_session(tmp_path, SESSION, alive=True)
        entry = next((tmp_path / "sessions").glob("*.json"))
        entry.write_text(
            entry.read_text(encoding="utf-8").replace('"procStart": "', '"procStart": "1'), encoding="utf-8"
        )
        assert SessionProcesses().run_alive(run) is False

    def test_an_unreadable_session_file_is_skipped(self, tmp_path: Path) -> None:
        a_run(tmp_path)
        a_session(tmp_path, SESSION, alive=True)
        (tmp_path / "sessions" / "1.json").write_text("{not json", encoding="utf-8")
        (tmp_path / "sessions" / "2.json").write_text('{"pid": true, "sessionId": "x"}', encoding="utf-8")
        assert SessionProcesses().live_sessions(tmp_path) == {SESSION}

    def test_a_folder_not_shaped_like_a_run_has_no_known_session(self, tmp_path: Path) -> None:
        a_session(tmp_path, SESSION, alive=True)
        assert SessionProcesses().run_alive(tmp_path / "elsewhere" / "wf_probe") is None
