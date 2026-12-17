from __future__ import annotations

import logging
from typing import Callable, Dict, Type

import pytest

from hscaffold.core.exception import SEError, SEException, SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport
from hscaffold.core.terminal.log.mask import SecretMask


class TestErrorReport:
    CAUSE = "Cannot write .claude/settings.json: permission denied."
    ACTION = "Fix the permission, then run hscaffold init again."

    def _raiser(self, error: BaseException) -> Callable[..., None]:
        def application(**kwargs: str) -> None:
            raise error

        return application

    def test_an_error_writes_its_cause_then_its_action_on_stderr_only(self, capsys: pytest.CaptureFixture[str]) -> None:
        code = ErrorReport().write(SEError(self.CAUSE, self.ACTION))
        captured = capsys.readouterr()
        assert captured.err == f"{self.CAUSE}\n{self.ACTION}\n"
        assert captured.out == ""
        assert code == ExitCode.FAILURE

    def test_an_invalid_model_exits_with_the_usage_code(self, capsys: pytest.CaptureFixture[str]) -> None:
        code = ErrorReport().write(SEInvalidModelException("Invalid port: 0.", "Give a port above zero."))
        assert code == ExitCode.USAGE

    def test_a_registered_secret_is_masked_in_the_cause(self, capsys: pytest.CaptureFixture[str]) -> None:
        mask = SecretMask()
        mask.register("s3cret-token")
        ErrorReport(mask).write(SEError("Cannot log in with s3cret-token.", self.ACTION))
        err = capsys.readouterr().err
        assert "s3cret-token" not in err
        assert "Cannot log in with ***." in err

    def test_guard_returns_success_and_gives_the_program_name(self) -> None:
        received: Dict[str, str] = {}

        def application(**kwargs: str) -> None:
            received.update(kwargs)

        assert ErrorReport().guard(application, "hscaffold") == ExitCode.SUCCESS
        assert received["prog_name"] == "hscaffold"

    @pytest.mark.parametrize(
        ("error_type", "expected"),
        [(SEInvalidModelException, ExitCode.USAGE), (SEError, ExitCode.FAILURE)],
    )
    def test_guard_reports_an_se_exception_with_its_exit_code(
        self,
        capsys: pytest.CaptureFixture[str],
        error_type: Type[SEException],
        expected: ExitCode,
    ) -> None:
        application = self._raiser(error_type(self.CAUSE, self.ACTION))
        assert ErrorReport().guard(application, "hscaffold") == expected
        assert capsys.readouterr().err == f"{self.CAUSE}\n{self.ACTION}\n"

    def test_guard_lets_a_system_exit_propagate(self) -> None:
        with pytest.raises(SystemExit):
            ErrorReport().guard(self._raiser(SystemExit(0)), "hscaffold")

    def test_guard_lets_a_value_error_propagate(self) -> None:
        with pytest.raises(ValueError, match="boom"):
            ErrorReport().guard(self._raiser(ValueError("boom")), "hscaffold")

    def test_write_logs_the_type_name_and_never_the_text(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG):
            ErrorReport().write(SEError(self.CAUSE, self.ACTION))
        assert "SEError" in caplog.text
        assert self.CAUSE not in caplog.text
        assert self.ACTION not in caplog.text
