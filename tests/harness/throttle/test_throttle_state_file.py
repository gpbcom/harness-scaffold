from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from bootstrap_harness.throttle.throttle_state_file import ThrottleStateFile


def a_repository(path: Path) -> Path:
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    return path


class TestThrottleStateFile:
    @pytest.fixture(autouse=True)
    def machine(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        monkeypatch.delenv("HS_THROTTLE_DIR", raising=False)
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "xdg"))

    def test_the_machine_folder_is_under_the_state_home_when_it_is_absolute(self, tmp_path: Path) -> None:
        assert ThrottleStateFile().machine_folder() == tmp_path / "xdg" / "hscaffold" / "throttle"

    @pytest.mark.parametrize("value", [None, "", "relative/state"])
    def test_the_machine_folder_falls_back_to_the_home_state_folder(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, value: str
    ) -> None:
        if value is None:
            monkeypatch.delenv("XDG_STATE_HOME")
        else:
            monkeypatch.setenv("XDG_STATE_HOME", value)
        expected = tmp_path / "home" / ".local" / "state" / "hscaffold" / "throttle"
        assert ThrottleStateFile().machine_folder() == expected

    def test_the_machine_folder_makes_nothing(self, tmp_path: Path) -> None:
        ThrottleStateFile().machine_folder()
        assert not (tmp_path / "xdg").exists()
        assert not (tmp_path / "home").exists()

    def test_two_repositories_share_one_folder_outside_both(self, tmp_path: Path) -> None:
        first, second = a_repository(tmp_path / "first"), a_repository(tmp_path / "second")
        state_file = ThrottleStateFile()
        folder = state_file.location(first)
        assert folder == state_file.location(second)
        assert folder == state_file.machine_folder()
        assert folder is not None
        for repository in (first, second):
            assert not folder.is_relative_to(repository)
            assert not (repository / ".git" / "erp" / "locks" / "throttle").exists()

    def test_location_without_make_does_not_make_the_folder(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path / "repo")
        state_file = ThrottleStateFile()
        folder = state_file.location(root, make=False)
        assert folder == state_file.machine_folder()
        assert not folder.exists()

    def test_location_makes_the_folder_by_default(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path / "repo")
        folder = ThrottleStateFile().location(root)
        assert folder is not None
        assert folder.is_dir()

    def test_a_folder_given_to_the_constructor_wins_for_any_root(self, tmp_path: Path) -> None:
        given = tmp_path / "given"
        root = a_repository(tmp_path / "repo")
        assert ThrottleStateFile(folder=given).location(root) == given
        assert ThrottleStateFile(folder=given).location(tmp_path / "elsewhere", make=False) == given

    def test_a_folder_named_by_the_environment_wins_for_any_root(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        named = tmp_path / "named"
        monkeypatch.setenv("HS_THROTTLE_DIR", str(named))
        root = a_repository(tmp_path / "repo")
        assert ThrottleStateFile().location(root) == named
        assert ThrottleStateFile().location(tmp_path / "elsewhere", make=False) == named

    def test_a_root_in_no_repository_gives_none(self, tmp_path: Path) -> None:
        plain = tmp_path / "plain"
        plain.mkdir()
        assert ThrottleStateFile().location(plain) is None

    def test_two_repositories_have_two_ids(self, tmp_path: Path) -> None:
        first, second = a_repository(tmp_path / "first"), a_repository(tmp_path / "second")
        state_file = ThrottleStateFile()
        assert state_file.repository_id(first) != state_file.repository_id(second)

    def test_one_repository_has_one_id_from_its_root_and_a_sub_folder(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path / "repo")
        sub = root / "sub"
        sub.mkdir()
        state_file = ThrottleStateFile()
        assert state_file.repository_id(root) == state_file.repository_id(sub)

    def test_a_folder_in_no_repository_has_its_resolved_path_as_id(self, tmp_path: Path) -> None:
        plain = tmp_path / "plain"
        plain.mkdir()
        assert ThrottleStateFile().repository_id(plain) == str(plain.resolve())
