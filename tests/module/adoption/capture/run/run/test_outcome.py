from __future__ import annotations

import hashlib
import os
import platform
from pathlib import Path
from typing import List, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureError,
    SECaptureStateNotReachedError,
    SECaptureTargetUnreachableError,
    SECaptureTimeoutError,
    SECaptureUnsupportedInterfaceError,
)
from hscaffold.model.module.adoption.capture.enums import ApplicationShotOutcome
from hscaffold.model.module.adoption.capture.shot.shot import ApplicationShot
from tests.module.adoption.capture.run.run.helpers import (
    SOURCES,
    a_png,
    executed,
    images,
    manifest_path,
    rows,
    staging_files,
)

OLD_TIME_S = 1_000_000_000


class TestOutcome:
    def test_every_shot_captured_is_taken_and_its_png_is_at_its_path(
        self, tmp_path: Path, shots: List[ApplicationShot]
    ) -> None:
        pngs = [a_png(shot.screen) for shot in shots]

        run, capture = executed(tmp_path, shots, pngs)

        assert [result.outcome for result in run.results] == [ApplicationShotOutcome.TAKEN] * len(shots)
        assert [(tmp_path / shot.path).read_bytes() for shot in shots] == pngs
        assert capture.asked == [request.output for request in run.requests]
        assert run.exit_code == ExitCode.SUCCESS
        assert staging_files(tmp_path) == []

    def test_each_result_describes_its_shot_in_the_order_of_the_shots(
        self, tmp_path: Path, shots: List[ApplicationShot]
    ) -> None:
        run, _ = executed(tmp_path, shots, [a_png(shot.screen) for shot in shots])

        described = [
            (result.path, result.screen, result.route, result.state, result.account, result.device, result.theme)
            for result in run.results
        ]
        assert described == [
            (shot.path, shot.screen, shot.route, shot.state, shot.account, shot.device, shot.theme) for shot in shots
        ]

    def test_a_second_run_with_the_same_bytes_changes_no_file_and_no_manifest(
        self, tmp_path: Path, shots: List[ApplicationShot]
    ) -> None:
        pngs = [a_png(shot.screen) for shot in shots]
        executed(tmp_path, shots, pngs)
        files = [tmp_path / shot.path for shot in shots] + [manifest_path(tmp_path)]
        for path in files:
            os.utime(path, (OLD_TIME_S, OLD_TIME_S))
        before = [path.read_bytes() for path in files]

        run, _ = executed(tmp_path, shots, pngs)

        assert [result.outcome for result in run.results] == [ApplicationShotOutcome.UNCHANGED] * len(shots)
        assert [path.read_bytes() for path in files] == before
        assert [path.stat().st_mtime for path in files] == [OLD_TIME_S] * len(files)
        assert run.exit_code == ExitCode.SUCCESS
        assert staging_files(tmp_path) == []

    def test_the_manifest_holds_one_application_row_per_published_shot(
        self, tmp_path: Path, shots: List[ApplicationShot]
    ) -> None:
        pngs = [a_png(shot.screen) for shot in shots]

        executed(tmp_path, shots, pngs)

        expected = {
            shot.path: {
                "path": shot.path,
                "screen": shot.screen,
                "state": shot.state,
                "persona": None,
                "device": shot.device,
                "theme": shot.theme,
                "sources": SOURCES,
                "width-px": 800,
                "height-px": 600,
                "digest": f"sha256:{hashlib.sha256(png).hexdigest()}",
                "browser": "stand-in",
                "system": platform.system().lower(),
                "origin": "application",
                "account": shot.account,
                "route": shot.route,
            }
            for shot, png in zip(shots, pngs, strict=True)
        }
        assert {row["path"]: row for row in rows(tmp_path)} == expected
        assert len(rows(tmp_path)) == len(shots)

    @pytest.mark.parametrize("error_type", [SECaptureStateNotReachedError, SECaptureTargetUnreachableError])
    def test_a_shot_that_cannot_be_reached_is_not_reached_and_the_run_goes_on(
        self, tmp_path: Path, shots: List[ApplicationShot], error_type: Type[SECaptureError]
    ) -> None:
        error = error_type("The screen could not be reached.", "Draw it by hand.")

        run, capture = executed(tmp_path, shots[:3], [a_png("orders"), error, a_png("users")])

        assert [result.outcome for result in run.results] == [
            ApplicationShotOutcome.TAKEN,
            ApplicationShotOutcome.NOT_REACHED,
            ApplicationShotOutcome.TAKEN,
        ]
        assert run.results[1].cause == error.cause
        assert len(capture.asked) == 3
        assert images(tmp_path) == sorted([shots[0].path, shots[2].path])
        assert [row["path"] for row in rows(tmp_path)] == sorted([shots[0].path, shots[2].path])
        assert run.exit_code == ExitCode.SUCCESS

    def test_a_shot_not_reached_again_keeps_the_screenshot_and_the_row_of_an_earlier_run(
        self, tmp_path: Path, shots: List[ApplicationShot]
    ) -> None:
        executed(tmp_path, shots[:2], [a_png("orders"), a_png("settings")])
        before = rows(tmp_path)
        error = SECaptureStateNotReachedError("The state normal is not reached.", "Draw it by hand.")

        executed(tmp_path, shots[:2], [a_png("orders"), error])

        assert (tmp_path / shots[1].path).read_bytes() == a_png("settings")
        assert rows(tmp_path) == before

    def test_an_interface_that_cannot_be_photographed_gives_not_captured(
        self, tmp_path: Path, shots: List[ApplicationShot]
    ) -> None:
        error = SECaptureUnsupportedInterfaceError("The interface is not supported.", "Use a web interface.")

        run, _ = executed(tmp_path, shots[:2], [error, a_png("settings")])

        assert [result.outcome for result in run.results] == [
            ApplicationShotOutcome.NOT_CAPTURED,
            ApplicationShotOutcome.TAKEN,
        ]
        assert run.results[0].cause == error.cause
        assert images(tmp_path) == [shots[1].path]
        assert run.exit_code == ExitCode.SUCCESS

    @pytest.mark.parametrize("error_type", [SECaptureTimeoutError, SECaptureError])
    def test_a_capture_that_fails_gives_failed_and_the_exit_code_failure(
        self, tmp_path: Path, shots: List[ApplicationShot], error_type: Type[SECaptureError]
    ) -> None:
        error = error_type("The page did not settle.", "Run again.")

        run, _ = executed(tmp_path, shots[:2], [error, a_png("settings")])

        assert [result.outcome for result in run.results] == [
            ApplicationShotOutcome.FAILED,
            ApplicationShotOutcome.TAKEN,
        ]
        assert run.results[0].cause == error.cause
        assert images(tmp_path) == [shots[1].path]
        assert [row["path"] for row in rows(tmp_path)] == [shots[1].path]
        assert run.exit_code == ExitCode.FAILURE

    def test_a_screenshot_that_cannot_be_written_gives_failed(
        self, tmp_path: Path, shots: List[ApplicationShot]
    ) -> None:
        (tmp_path / shots[0].path).mkdir(parents=True)

        run, _ = executed(tmp_path, shots[:2], [a_png("orders"), a_png("settings")])

        assert [result.outcome for result in run.results] == [
            ApplicationShotOutcome.FAILED,
            ApplicationShotOutcome.TAKEN,
        ]
        assert shots[0].path in str(run.results[0].cause)
        assert [row["path"] for row in rows(tmp_path)] == [shots[1].path]
        assert staging_files(tmp_path) == []

    def test_a_run_that_publishes_nothing_writes_no_manifest(
        self, tmp_path: Path, shots: List[ApplicationShot]
    ) -> None:
        error = SECaptureTargetUnreachableError("The page cannot be opened.", "Check the address.")

        executed(tmp_path, shots[:1], [error])

        assert not manifest_path(tmp_path).exists()
