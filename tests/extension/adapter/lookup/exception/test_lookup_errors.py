from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.adapter.lookup import exception as lookup_exceptions
from hscaffold.extension.adapter.lookup.exception import SELookupAdapterInvalidError, SELookupError


class TestLookupErrors:
    def test_the_package_exports_the_family_sorted(self) -> None:
        assert lookup_exceptions.__all__ == ["SELookupAdapterInvalidError", "SELookupError"]

    def test_the_base_error_subclasses_the_engine_error(self) -> None:
        assert issubclass(SELookupError, SEError)
        assert SELookupError("Cause.", "Action.").exit_code == ExitCode.FAILURE

    def test_an_invalid_adapter_is_a_usage_error_with_its_cause_and_action(self) -> None:
        error = SELookupAdapterInvalidError("The cause.", "The action.")
        assert isinstance(error, SELookupError)
        assert error.exit_code == ExitCode.USAGE
        assert (error.cause, error.action) == ("The cause.", "The action.")
