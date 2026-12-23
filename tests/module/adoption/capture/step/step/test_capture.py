from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from tests.module.adoption.capture.step.step.helpers import (
    APPLICATION,
    MANIFEST,
    MARKER,
    SCREENS,
    a_gui,
    a_harness,
    a_marking_command,
    a_project,
    a_step,
    an_adoption,
    an_application,
    an_inventory,
    entries,
    expected_shots,
    images,
    is_stopped,
    run,
    snapshot,
)


class TestCapture:
    @pytest.mark.usefixtures("chromium")
    def test_one_image_of_each_screen_state_device_and_theme_has_an_application_row(
        self, tmp_path: Path, port: int
    ) -> None:
        a_project(tmp_path, port)
        step, _ = a_step(tmp_path)
        run(step)
        assert step.exit_code == ExitCode.SUCCESS
        rows = entries(tmp_path)
        expected = expected_shots(SCREENS)
        assert {(row["route"], row["state"], row["device"], row["theme"]) for row in rows} == expected
        assert len(rows) == len(expected)
        assert {(row["origin"], row["account"]) for row in rows} == {("application", "clerk")}
        assert sorted(tmp_path / str(row["path"]) for row in rows) == images(tmp_path)
        assert all(image.read_bytes().startswith(b"\x89PNG") for image in images(tmp_path))
        assert [str(result.outcome) for result in step.results] == ["taken"] * len(expected)

    @pytest.mark.usefixtures("chromium")
    def test_a_second_run_leaves_every_file_and_the_manifest_unchanged(self, tmp_path: Path, port: int) -> None:
        a_project(tmp_path, port)
        first, _ = a_step(tmp_path)
        run(first)
        before = snapshot(tmp_path)
        manifest = (tmp_path / MANIFEST).read_bytes()
        second, _ = a_step(tmp_path)
        run(second)
        assert second.exit_code == ExitCode.SUCCESS
        assert snapshot(tmp_path) == before
        assert (tmp_path / MANIFEST).read_bytes() == manifest
        assert [str(result.outcome) for result in second.results] == ["unchanged"] * len(expected_shots(SCREENS))

    @pytest.mark.usefixtures("chromium")
    def test_nothing_is_written_in_the_folder_of_the_application(self, tmp_path: Path, port: int) -> None:
        a_project(tmp_path, port)
        before = snapshot(tmp_path / APPLICATION)
        step, _ = a_step(tmp_path)
        run(step)
        assert images(tmp_path)
        assert snapshot(tmp_path / APPLICATION) == before

    @pytest.mark.parametrize("missing", ["harness-file", "gui", "interface", "inventory"])
    def test_a_project_without_an_interface_or_an_inventory_is_left_alone(
        self, tmp_path: Path, port: int, missing: str
    ) -> None:
        an_application(tmp_path)
        gui = a_gui(an_adoption(port, command=a_marking_command()))
        if missing == "interface":
            gui["interfaces"] = []
        if missing != "harness-file":
            a_harness(tmp_path, None if missing == "gui" else gui)
        if missing != "inventory":
            an_inventory(tmp_path, SCREENS)
        before = snapshot(tmp_path)
        step, probe = a_step(tmp_path)
        run(step)
        assert step.exit_code == ExitCode.SUCCESS
        assert step.results == []
        assert probe.output.getvalue() == ""
        assert not (tmp_path / MARKER).exists()
        assert is_stopped(port, 1)
        assert snapshot(tmp_path) == before
