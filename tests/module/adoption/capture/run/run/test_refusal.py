from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Optional, Union

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.capture.exception import SECaptureError, SECaptureRefusedError
from hscaffold.model.module.adoption.capture.enums import ApplicationShotOutcome
from hscaffold.model.module.adoption.capture.shot.shot import ApplicationShot
from hscaffold.module.adoption.capture.run.run import ApplicationCaptureRun
from tests.module.adoption.capture.run.run.helpers import a_png, a_shot, executed, images, rows, staging_files

LEAKED = "jane.doe@acme-corp.com"


def a_refusal() -> SECaptureRefusedError:
    return SECaptureRefusedError(f"The page shows real-looking personal data: {LEAKED}.", "Use test data.")


class TestRefusal:
    @pytest.mark.parametrize(("account", "named"), [("clerk", "clerk"), (None, "none")])
    def test_the_refused_shot_names_the_page_text_and_the_account(
        self, tmp_path: Path, account: Optional[str], named: str
    ) -> None:
        refusal = a_refusal()

        run, _ = executed(tmp_path, [a_shot("orders", account=account)], [refusal])

        assert run.results[0].outcome is ApplicationShotOutcome.REFUSED
        assert run.results[0].cause == f"{refusal.cause} Account: {named}."
        assert LEAKED in str(run.results[0].cause)

    def test_every_later_shot_is_not_captured_and_never_asked_for(
        self, tmp_path: Path, shots: List[ApplicationShot]
    ) -> None:
        answers: List[Union[bytes, SECaptureError]] = [a_png("orders"), a_refusal(), a_png("users"), a_png("about")]

        run, capture = executed(tmp_path, shots, answers)

        assert [result.outcome for result in run.results] == [
            ApplicationShotOutcome.TAKEN,
            ApplicationShotOutcome.REFUSED,
            ApplicationShotOutcome.NOT_CAPTURED,
            ApplicationShotOutcome.NOT_CAPTURED,
        ]
        assert [result.cause for result in run.results[2:]] == [ApplicationCaptureRun.STOPPED_CAUSE] * 2
        assert capture.asked == [request.output for request in run.requests[:2]]
        assert run.exit_code == ExitCode.FAILURE

    def test_no_image_of_the_refused_page_is_written_and_the_earlier_ones_stay(
        self, tmp_path: Path, shots: List[ApplicationShot]
    ) -> None:
        run, _ = executed(tmp_path, shots, [a_png("orders"), a_refusal(), a_png("users"), a_png("about")])

        assert images(tmp_path) == [shots[0].path]
        assert (tmp_path / shots[0].path).read_bytes() == a_png("orders")
        assert [row["path"] for row in rows(tmp_path)] == [shots[0].path]
        assert staging_files(tmp_path) == []
        assert run.exit_code == ExitCode.FAILURE

    def test_the_text_of_the_refused_page_is_never_logged(
        self, tmp_path: Path, shots: List[ApplicationShot], caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)

        executed(tmp_path, shots[:2], [a_png("orders"), a_refusal()])

        assert LEAKED not in caplog.text
