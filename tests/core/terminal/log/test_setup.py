from __future__ import annotations

import logging
import sys
from typing import Dict, Iterator, List

import pytest

from hscaffold.core.terminal.log.mask import SecretMask
from hscaffold.core.terminal.log.setup import LogSetup


class TestLogSetup:
    @pytest.fixture(autouse=True)
    def _isolate_logger(self) -> Iterator[None]:
        logger = logging.getLogger("hscaffold")
        level = logger.level
        yield
        for handler in list(logger.handlers):
            if handler.get_name() == "hscaffold-stderr":
                logger.removeHandler(handler)
                handler.close()
        logger.setLevel(level)

    def _environment(self, value: str) -> Dict[str, str]:
        return {"HSCAFFOLD_LOG_LEVEL": value}

    def _handlers(self) -> List[logging.Handler]:
        return [h for h in logging.getLogger("hscaffold").handlers if h.get_name() == "hscaffold-stderr"]

    @pytest.mark.parametrize("environment", [{}, {"HSCAFFOLD_LOG_LEVEL": ""}])
    def test_an_unset_or_empty_variable_gives_warning(self, environment: Dict[str, str]) -> None:
        assert LogSetup(environment).level() == logging.WARNING

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("DEBUG", logging.DEBUG),
            ("INFO", logging.INFO),
            ("WARNING", logging.WARNING),
            ("ERROR", logging.ERROR),
            ("CRITICAL", logging.CRITICAL),
        ],
    )
    def test_each_level_name_gives_its_level(self, name: str, expected: int) -> None:
        assert LogSetup(self._environment(name)).level() == expected

    @pytest.mark.parametrize("value", ["debug", " Debug "])
    def test_a_name_in_any_case_or_with_spaces_gives_debug(self, value: str) -> None:
        assert LogSetup(self._environment(value)).level() == logging.DEBUG

    def test_an_unknown_name_gives_warning(self) -> None:
        assert LogSetup(self._environment("LOUD")).level() == logging.WARNING

    @pytest.mark.parametrize(
        "environment",
        [
            {},
            {"HSCAFFOLD_LOG_LEVEL": ""},
            {"HSCAFFOLD_LOG_LEVEL": "DEBUG"},
            {"HSCAFFOLD_LOG_LEVEL": "INFO"},
            {"HSCAFFOLD_LOG_LEVEL": "WARNING"},
            {"HSCAFFOLD_LOG_LEVEL": "ERROR"},
            {"HSCAFFOLD_LOG_LEVEL": "CRITICAL"},
        ],
    )
    def test_an_unset_empty_or_known_value_is_known(self, environment: Dict[str, str]) -> None:
        assert LogSetup(environment).is_known() is True

    def test_an_unknown_value_is_not_known(self) -> None:
        assert LogSetup(self._environment("LOUD")).is_known() is False

    def test_configure_returns_the_named_stderr_handler_with_the_format_and_the_mask(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        mask = SecretMask()
        handler = LogSetup({}, mask).configure()
        assert isinstance(handler, logging.StreamHandler)
        assert handler.get_name() == "hscaffold-stderr"
        assert handler.stream is sys.stderr
        assert handler.formatter is not None
        assert handler.formatter._fmt == LogSetup.FORMAT
        assert mask in handler.filters

    def test_configure_sets_the_level_of_the_logger(self) -> None:
        LogSetup(self._environment("INFO")).configure()
        assert logging.getLogger("hscaffold").level == logging.INFO

    def test_configuring_twice_leaves_one_handler(self) -> None:
        setup = LogSetup({})
        setup.configure()
        setup.configure()
        assert len(self._handlers()) == 1

    def test_at_error_only_the_error_line_reaches_stderr(self, capsys: pytest.CaptureFixture[str]) -> None:
        LogSetup(self._environment("ERROR")).configure()
        logger = logging.getLogger("hscaffold.anything")
        logger.debug("quiet")
        logger.error("loud")
        captured = capsys.readouterr()
        assert "quiet" not in captured.err
        assert "ERROR hscaffold.anything: loud" in captured.err
        assert captured.out == ""

    def test_at_debug_the_debug_line_reaches_stderr_in_the_format(self, capsys: pytest.CaptureFixture[str]) -> None:
        LogSetup(self._environment("DEBUG")).configure()
        logging.getLogger("hscaffold.anything").debug("hello")
        assert "DEBUG hscaffold.anything: hello" in capsys.readouterr().err

    def test_an_unknown_value_writes_one_warning_that_never_quotes_it(self, capsys: pytest.CaptureFixture[str]) -> None:
        LogSetup(self._environment("LOUD")).configure()
        captured = capsys.readouterr()
        lines = [line for line in captured.err.splitlines() if line.strip()]
        assert len(lines) == 1
        assert lines[0].startswith("WARNING")
        assert "HSCAFFOLD_LOG_LEVEL" in lines[0]
        assert "LOUD" not in captured.err
        assert captured.out == ""
        assert logging.getLogger("hscaffold").level == logging.WARNING

    def test_a_registered_secret_never_appears_on_stderr(self, capsys: pytest.CaptureFixture[str]) -> None:
        mask = SecretMask()
        mask.register("s3cr3t-value")
        LogSetup(self._environment("DEBUG"), mask).configure()
        logging.getLogger("hscaffold.vault").debug("token is s3cr3t-value")
        err = capsys.readouterr().err
        assert "s3cr3t-value" not in err
        assert "***" in err
