from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.change.exception import (
    SESpecChangeError,
    SESpecChangeFormatOff,
    SESpecChangeNotMerged,
    SESpecChangeNotOpen,
    SESpecChangeProposalExists,
    SESpecChangeProposalInvalid,
    SESpecChangeProposalMissing,
    SESpecChangeTicketInvalid,
)
from hscaffold.module.spec.exception import SESpecError


class TestExit:
    @pytest.mark.parametrize(
        ("error", "code"),
        [
            (SESpecChangeError, ExitCode.FAILURE),
            (SESpecChangeFormatOff, ExitCode.FAILURE),
            (SESpecChangeNotMerged, ExitCode.FAILURE),
            (SESpecChangeNotOpen, ExitCode.FAILURE),
            (SESpecChangeProposalExists, ExitCode.FAILURE),
            (SESpecChangeProposalInvalid, ExitCode.FAILURE),
            (SESpecChangeProposalMissing, ExitCode.USAGE),
            (SESpecChangeTicketInvalid, ExitCode.USAGE),
        ],
    )
    def test_each_error_has_its_exit_code(self, error: Type[SESpecChangeError], code: ExitCode) -> None:
        assert error.EXIT_CODE is code
        assert error("A cause.", "An action.").exit_code is code

    @pytest.mark.parametrize(
        "error",
        [
            SESpecChangeFormatOff,
            SESpecChangeNotMerged,
            SESpecChangeNotOpen,
            SESpecChangeProposalExists,
            SESpecChangeProposalInvalid,
            SESpecChangeProposalMissing,
            SESpecChangeTicketInvalid,
        ],
    )
    def test_each_error_extends_the_change_error(self, error: Type[SESpecChangeError]) -> None:
        assert issubclass(error, SESpecChangeError)

    def test_the_change_error_is_a_spec_error(self) -> None:
        assert issubclass(SESpecChangeError, SESpecError)
