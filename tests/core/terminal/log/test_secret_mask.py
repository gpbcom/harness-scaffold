from __future__ import annotations

import io
import logging
import sys
from typing import List

import pytest

from hscaffold.core.terminal.log.mask import SecretMask


class TestSecretMask:
    SECRET = "s3cr3t-value"

    def test_nothing_registered_leaves_the_text_unchanged(self) -> None:
        assert SecretMask().mask("plain text") == "plain text"

    def test_a_registered_secret_is_masked_everywhere(self) -> None:
        mask = SecretMask()
        mask.register(self.SECRET)
        text = f"a {self.SECRET} b {self.SECRET}"
        assert mask.mask(text) == f"a {SecretMask.MASK} b {SecretMask.MASK}"

    def test_the_longer_of_two_nested_secrets_is_masked_whole(self) -> None:
        mask = SecretMask()
        mask.register("abc")
        mask.register("abcdef")
        result = mask.mask("key=abcdef")
        assert result == f"key={SecretMask.MASK}"
        assert "def" not in result

    @pytest.mark.parametrize("secret", ["", " ", "  \t\n"])
    def test_an_empty_or_blank_secret_is_ignored(self, secret: str) -> None:
        mask = SecretMask()
        mask.register(secret)
        assert mask.secrets == set()
        assert mask.mask("some text here") == "some text here"

    def test_registering_the_same_value_twice_keeps_one_entry(self) -> None:
        mask = SecretMask()
        mask.register(self.SECRET)
        mask.register(self.SECRET)
        assert mask.secrets == {self.SECRET}

    def test_filter_masks_the_message_and_empties_the_arguments(self) -> None:
        mask = SecretMask()
        mask.register(self.SECRET)
        record = logging.LogRecord("t", logging.INFO, __file__, 1, "token %s", (self.SECRET,), None)
        assert mask.filter(record) is True
        assert SecretMask.MASK in record.getMessage()
        assert self.SECRET not in record.getMessage()
        assert record.args == ()

    def test_filter_masks_the_traceback_in_exc_text(self) -> None:
        mask = SecretMask()
        mask.register(self.SECRET)
        try:
            raise ValueError(f"bad {self.SECRET}")
        except ValueError:
            exc_info = sys.exc_info()
        record = logging.LogRecord("t", logging.ERROR, __file__, 1, "failed", None, exc_info)
        assert mask.filter(record) is True
        assert record.exc_text
        assert "Traceback" in record.exc_text
        assert SecretMask.MASK in record.exc_text
        assert self.SECRET not in record.exc_text

    @pytest.mark.parametrize("level", [logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR])
    def test_a_secret_logged_at_any_level_never_reaches_the_handler(self, level: int) -> None:
        mask = SecretMask()
        mask.register(self.SECRET)
        stream = io.StringIO()
        handler = logging.StreamHandler(stream)
        handler.addFilter(mask)
        logger = logging.getLogger(f"test_secret_mask.level.{level}")
        logger.setLevel(logging.DEBUG)
        logger.propagate = False
        logger.addHandler(handler)
        try:
            logger.log(level, "token %s", self.SECRET)
        finally:
            logger.removeHandler(handler)
        assert SecretMask.MASK in stream.getvalue()
        assert self.SECRET not in stream.getvalue()

    def test_a_secret_in_a_logged_exception_never_reaches_the_handler(self) -> None:
        mask = SecretMask()
        mask.register(self.SECRET)
        stream = io.StringIO()
        handler = logging.StreamHandler(stream)
        handler.addFilter(mask)
        logger = logging.getLogger("test_secret_mask.exception")
        logger.setLevel(logging.DEBUG)
        logger.propagate = False
        logger.addHandler(handler)
        try:
            try:
                raise ValueError(f"bad {self.SECRET}")
            except ValueError:
                logger.exception("failed with %s", self.SECRET)
        finally:
            logger.removeHandler(handler)
        assert SecretMask.MASK in stream.getvalue()
        assert self.SECRET not in stream.getvalue()

    def test_register_logs_at_debug_without_the_value(self, caplog: pytest.LogCaptureFixture) -> None:
        mask = SecretMask()
        with caplog.at_level(logging.DEBUG):
            mask.register(self.SECRET)
        records: List[logging.LogRecord] = list(caplog.records)
        assert all(self.SECRET not in record.getMessage() for record in records)
        assert self.SECRET not in caplog.text
