from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Dict, Iterator, List

import pytest

from hscaffold.core.terminal.log.mask import SecretMask
from hscaffold.core.terminal.log.setup import LogSetup


class TestLogSetup:
    @pytest.fixture(autouse=True)
    def _isolate_logger(self) -> Iterator[None]:
        logger = logging.getLogger("hscaffold")
        level = logger.level
        propagate = logger.propagate
        yield
        for handler in list(logger.handlers):
            logger.removeHandler(handler)
            handler.close()
        logger.setLevel(level)
        logger.propagate = propagate

    def _environment(self, value: str) -> Dict[str, str]:
        return {"HSCAFFOLD_LOG_LEVEL": value}

    def _handlers(self) -> List[logging.Handler]:
        return list(logging.getLogger("hscaffold").handlers)

    def _file_handler(self) -> RotatingFileHandler:
        found = [h for h in self._handlers() if isinstance(h, RotatingFileHandler)]
        assert len(found) == 1
        return found[0]

    def _state(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Dict[str, str]:
        monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
        return {"XDG_STATE_HOME": str(tmp_path / "state")}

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

    def test_the_console_handler_writes_to_stderr_never_stdout(self) -> None:
        handler = LogSetup({}).configure()
        assert isinstance(handler, logging.StreamHandler)
        assert not isinstance(handler, RotatingFileHandler)
        assert handler.stream is sys.stderr
        assert handler.stream is not sys.stdout

    @pytest.mark.parametrize(
        ("value", "expected"),
        [("INFO", logging.INFO), ("DEBUG", logging.DEBUG), ("", logging.WARNING), ("LOUD", logging.WARNING)],
    )
    def test_the_console_handler_is_at_the_level_of_the_variable(self, value: str, expected: int) -> None:
        handler = LogSetup(self._environment(value)).configure()
        assert handler.level == expected

    def test_the_console_handler_is_at_warning_when_the_variable_is_unset(self) -> None:
        assert LogSetup({}).configure().level == logging.WARNING

    def test_at_error_only_the_error_line_reaches_stderr(self, capsys: pytest.CaptureFixture[str]) -> None:
        LogSetup(self._environment("ERROR")).configure()
        logger = logging.getLogger("hscaffold.anything")
        logger.debug("quiet")
        logger.error("loud")
        captured = capsys.readouterr()
        assert "quiet" not in captured.err
        assert "loud" in captured.err
        assert captured.out == ""

    def test_at_debug_stdout_holds_no_log_line(self, capsys: pytest.CaptureFixture[str]) -> None:
        LogSetup(self._environment("DEBUG")).configure()
        logging.getLogger("hscaffold.anything").debug("hello")
        captured = capsys.readouterr()
        assert "hello" in captured.err
        assert captured.out == ""

    def test_the_file_handler_rotates_at_ten_mebibytes_with_five_backups(self) -> None:
        LogSetup({}).configure()
        handler = self._file_handler()
        assert handler.maxBytes == 10485760
        assert handler.backupCount == 5
        assert handler.encoding == "utf-8"
        assert handler.level == logging.DEBUG

    def test_the_file_is_in_the_log_folder_of_the_user(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        environment = self._state(tmp_path, monkeypatch)
        LogSetup(environment).configure()
        expected = tmp_path / "state" / "hscaffold" / "logs" / "hscaffold.log"
        assert Path(self._file_handler().baseFilename) == expected

    def test_the_file_is_never_in_the_working_folder(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        work = tmp_path / "work"
        work.mkdir()
        monkeypatch.chdir(work)
        environment = self._state(tmp_path, monkeypatch)
        LogSetup(environment).configure()
        logging.getLogger("hscaffold.anything").debug("hello")
        assert list(work.iterdir()) == []
        assert work not in Path(self._file_handler().baseFilename).parents

    def test_the_log_folder_is_created_when_missing(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        environment = self._state(tmp_path, monkeypatch)
        assert not (tmp_path / "state").exists()
        LogSetup(environment).configure()
        assert (tmp_path / "state" / "hscaffold" / "logs").is_dir()

    def test_a_debug_line_is_written_to_the_file(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        environment = self._state(tmp_path, monkeypatch)
        LogSetup(environment).configure()
        logging.getLogger("hscaffold.anything").debug("written line")
        self._file_handler().flush()
        text = (tmp_path / "state" / "hscaffold" / "logs" / "hscaffold.log").read_text(encoding="utf-8")
        assert "written line" in text

    def test_a_log_folder_that_cannot_be_created_leaves_the_console_with_one_warning(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        blocker = tmp_path / "blocker"
        blocker.write_text("a file, not a folder", encoding="utf-8")
        monkeypatch.setenv("XDG_STATE_HOME", str(blocker))
        handler = LogSetup({"XDG_STATE_HOME": str(blocker)}).configure()
        assert handler in self._handlers()
        assert not [h for h in self._handlers() if isinstance(h, RotatingFileHandler)]
        captured = capsys.readouterr()
        lines = [line for line in captured.err.splitlines() if line.strip()]
        assert len(lines) == 1
        assert "WARNING" in lines[0]
        assert captured.out == ""
        logging.getLogger("hscaffold.anything").error("still runs")
        assert "still runs" in capsys.readouterr().err

    def test_an_unknown_value_writes_one_warning_that_never_quotes_it(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        environment = {**self._state(tmp_path, monkeypatch), **self._environment("LOUD")}
        LogSetup(environment).configure()
        captured = capsys.readouterr()
        lines = [line for line in captured.err.splitlines() if line.strip()]
        assert len(lines) == 1
        assert "WARNING" in lines[0]
        assert "HSCAFFOLD_LOG_LEVEL" in lines[0]
        assert "LOUD" not in captured.err
        assert captured.out == ""

    def test_the_mask_given_is_on_both_handlers(self) -> None:
        mask = SecretMask()
        console = LogSetup({}, mask).configure()
        assert mask in console.filters
        assert mask in self._file_handler().filters

    def test_a_registered_secret_never_appears_on_stderr(self, capsys: pytest.CaptureFixture[str]) -> None:
        mask = SecretMask()
        mask.register("s3cr3t-value")
        LogSetup(self._environment("DEBUG"), mask).configure()
        logging.getLogger("hscaffold.vault").debug("token is s3cr3t-value")
        err = capsys.readouterr().err
        assert "s3cr3t-value" not in err
        assert "***" in err

    def test_a_registered_secret_never_appears_in_the_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        environment = self._state(tmp_path, monkeypatch)
        mask = SecretMask()
        mask.register("s3cr3t-value")
        LogSetup(environment, mask).configure()
        logging.getLogger("hscaffold.vault").debug("token is s3cr3t-value")
        self._file_handler().flush()
        text = (tmp_path / "state" / "hscaffold" / "logs" / "hscaffold.log").read_text(encoding="utf-8")
        assert "s3cr3t-value" not in text
        assert "***" in text

    def test_configuring_twice_adds_no_second_handler(self) -> None:
        setup = LogSetup({})
        setup.configure()
        first = len(self._handlers())
        setup.configure()
        assert len(self._handlers()) == first
