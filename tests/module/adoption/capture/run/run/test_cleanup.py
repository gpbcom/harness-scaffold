from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Union

import pytest

from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureError,
    SECaptureRefusedError,
    SECaptureTimeoutError,
    SECaptureUnavailableError,
)
from hscaffold.model.module.adoption.capture.shot.shot import ApplicationShot
from tests.module.adoption.capture.run.run.helpers import a_capture, a_png, a_run, executed, staging_files


def an_unavailable() -> SECaptureUnavailableError:
    return SECaptureUnavailableError("No browser is installed.", "Install one.")


class TestCleanup:
    def test_an_unavailable_capture_propagates_and_is_closed_once(
        self, tmp_path: Path, shots: List[ApplicationShot]
    ) -> None:
        capture = a_capture(tmp_path, shots[:2], [a_png("orders"), an_unavailable()])
        run = a_run(tmp_path, shots[:2], capture)

        with pytest.raises(SECaptureUnavailableError):
            asyncio.run(run.execute())

        assert capture.closed_count == 1
        assert staging_files(tmp_path) == []

    def test_an_unavailable_capture_at_initialize_propagates_and_captures_nothing(
        self, tmp_path: Path, shots: List[ApplicationShot]
    ) -> None:
        capture = a_capture(tmp_path, shots[:1], [a_png("orders")], initialize_error=an_unavailable())
        run = a_run(tmp_path, shots[:1], capture)

        with pytest.raises(SECaptureUnavailableError):
            asyncio.run(run.execute())

        assert capture.asked == []

    def test_close_is_safe_after_a_failed_initialize_and_twice(
        self, tmp_path: Path, shots: List[ApplicationShot]
    ) -> None:
        capture = a_capture(tmp_path, shots[:1], [a_png("orders")], initialize_error=an_unavailable())
        run = a_run(tmp_path, shots[:1], capture)

        async def scenario() -> None:
            with pytest.raises(SECaptureUnavailableError):
                await run.initialize()
            await run.close()
            await run.close()

        asyncio.run(scenario())

    def test_close_closes_the_capture_and_is_safe_twice(self, tmp_path: Path, shots: List[ApplicationShot]) -> None:
        capture = a_capture(tmp_path, shots[:1], [a_png("orders")])
        run = a_run(tmp_path, shots[:1], capture)

        async def scenario() -> None:
            await run.initialize()
            assert run.capture is capture
            assert capture.initialized_count == 1
            await run.close()
            assert capture.closed_count == 1
            await run.close()

        asyncio.run(scenario())

    def test_close_never_raises_when_the_capture_fails_to_close(
        self, tmp_path: Path, shots: List[ApplicationShot]
    ) -> None:
        failure = SECaptureError("The browser did not close.", "Stop it by hand.")
        capture = a_capture(tmp_path, shots[:1], [a_png("orders")], close_error=failure)
        run = a_run(tmp_path, shots[:1], capture)

        asyncio.run(run.execute())

        assert capture.closed_count == 1

    def test_close_removes_the_staging_files_left_on_disk(self, tmp_path: Path, shots: List[ApplicationShot]) -> None:
        capture = a_capture(tmp_path, shots[:2], [a_png("orders"), a_png("settings")])
        run = a_run(tmp_path, shots[:2], capture)
        for request in run.requests:
            Path(request.output).parent.mkdir(parents=True, exist_ok=True)
            Path(request.output).write_bytes(a_png("left over"))

        asyncio.run(run.close())

        assert staging_files(tmp_path) == []

    @pytest.mark.parametrize(
        "answer",
        [
            a_png("orders"),
            SECaptureTimeoutError("The page did not settle.", "Run again."),
            SECaptureRefusedError("The page shows real-looking personal data.", "Use test data."),
        ],
        ids=["success", "failure", "refusal"],
    )
    def test_no_staging_file_is_left_after_a_run(
        self, tmp_path: Path, shots: List[ApplicationShot], answer: Union[bytes, SECaptureError]
    ) -> None:
        _, capture = executed(tmp_path, shots[:2], [answer, a_png("settings")])

        assert staging_files(tmp_path) == []
        assert capture.closed_count == 1
