from __future__ import annotations

# Standard library imports
import logging
from typing import List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.capture.account.account import CaptureAccountGuard
from hscaffold.module.adoption.capture.exception import SEAdoptionCaptureRealAccountError


class TestCaptureAccountGuard:
    def test_the_test_kind_is_the_word_test(self) -> None:
        assert CaptureAccountGuard.TEST_KIND == "test"

    @pytest.mark.parametrize(
        "accounts",
        [[], [("admin", "test")], [("admin", "test"), ("member", "test")]],
    )
    def test_no_account_or_only_test_accounts_pass(self, accounts: List[Tuple[str, Optional[str]]]) -> None:
        CaptureAccountGuard().refuse_real(accounts)

    @pytest.mark.parametrize("kind", [None, "real", "production", "", "Test", "TEST", " test", "test "])
    def test_an_account_whose_kind_is_not_exactly_test_is_refused_by_name(self, kind: Optional[str]) -> None:
        with pytest.raises(SEAdoptionCaptureRealAccountError) as refusal:
            CaptureAccountGuard().refuse_real([("clerk-real", kind)])
        assert "The account clerk-real is not a test account." in refusal.value.cause

    def test_the_cause_names_every_refused_account_in_input_order_and_only_those(self) -> None:
        accounts: List[Tuple[str, Optional[str]]] = [
            ("zed-owner", None),
            ("member-one", "test"),
            ("abe-clerk", "real"),
            ("member-two", "test"),
            ("mid-guest", "demo"),
        ]
        with pytest.raises(SEAdoptionCaptureRealAccountError) as refusal:
            CaptureAccountGuard().refuse_real(accounts)
        cause = refusal.value.cause
        sentences = [f"The account {name} is not a test account." for name in ("zed-owner", "abe-clerk", "mid-guest")]
        assert all(sentence in cause for sentence in sentences)
        assert sorted(sentences, key=cause.index) == sentences
        assert cause.count("is not a test account.") == len(sentences)
        assert "member-one" not in cause
        assert "member-two" not in cause

    def test_the_action_asks_to_declare_the_account_as_a_test_account_or_remove_it(self) -> None:
        with pytest.raises(SEAdoptionCaptureRealAccountError) as refusal:
            CaptureAccountGuard().refuse_real([("clerk-real", "real")])
        assert "kind: test" in refusal.value.action
        assert "remove" in refusal.value.action.lower()

    def test_the_refusal_exits_with_the_usage_code(self) -> None:
        with pytest.raises(SEAdoptionCaptureRealAccountError) as refusal:
            CaptureAccountGuard().refuse_real([("clerk-real", None)])
        assert refusal.value.exit_code == ExitCode.USAGE

    def test_the_cause_names_no_credential_key(self) -> None:
        with pytest.raises(SEAdoptionCaptureRealAccountError) as refusal:
            CaptureAccountGuard().refuse_real([("clerk-real", "real")])
        assert "credential" not in refusal.value.cause.lower()

    def test_the_refusal_is_logged_as_an_error_with_the_count_and_no_account_name(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        with pytest.raises(SEAdoptionCaptureRealAccountError):
            CaptureAccountGuard().refuse_real([("zed-owner", None), ("admin", "test"), ("abe-clerk", "real")])
        errors = [record.getMessage() for record in caplog.records if record.levelno == logging.ERROR]
        assert len(errors) == 1
        assert "2" in errors[0]
        assert "zed-owner" not in caplog.text
        assert "abe-clerk" not in caplog.text
