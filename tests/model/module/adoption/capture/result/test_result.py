from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.capture.enums import ApplicationShotOutcome
from hscaffold.model.module.adoption.capture.result.exception import (
    SEApplicationShotResultInvalidAccount,
    SEApplicationShotResultInvalidCause,
    SEApplicationShotResultInvalidDevice,
    SEApplicationShotResultInvalidOutcome,
    SEApplicationShotResultInvalidPath,
    SEApplicationShotResultInvalidRoute,
    SEApplicationShotResultInvalidScreen,
    SEApplicationShotResultInvalidState,
    SEApplicationShotResultInvalidTheme,
    SEInvalidApplicationShotResultException,
)
from hscaffold.model.module.adoption.capture.result.result import ApplicationShotResult


def the_values() -> Dict[str, JsonValue]:
    return {
        "path": "shots/shop/orders.png",
        "screen": "Orders",
        "route": "/orders",
        "state": "empty",
        "device": "desktop",
        "theme": "light",
        "outcome": "taken",
    }


class TestApplicationShotResult:
    def test_defaults(self) -> None:
        result = ApplicationShotResult.model_validate(the_values())
        assert result.account is None
        assert result.cause is None
        assert result.outcome is ApplicationShotOutcome.TAKEN

    def test_full_valid_construction(self) -> None:
        result = ApplicationShotResult(
            path="shots/shop/orders.png",
            screen="Orders",
            route="/orders",
            state="empty",
            account="admin",
            device="desktop",
            theme="light",
            outcome=ApplicationShotOutcome.NOT_REACHED,
            cause="The sign-in page was shown.",
        )
        assert (result.path, result.screen, result.route) == ("shots/shop/orders.png", "Orders", "/orders")
        assert (result.state, result.account, result.device, result.theme) == ("empty", "admin", "desktop", "light")
        assert result.outcome is ApplicationShotOutcome.NOT_REACHED
        assert result.cause == "The sign-in page was shown."

    def test_none_becomes_the_default(self) -> None:
        result = ApplicationShotResult.model_validate({**the_values(), "account": None, "cause": None})
        assert result.account is None
        assert result.cause is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("path", "", SEApplicationShotResultInvalidPath),
            ("path", None, SEApplicationShotResultInvalidPath),
            ("path", True, SEApplicationShotResultInvalidPath),
            ("screen", "", SEApplicationShotResultInvalidScreen),
            ("screen", None, SEApplicationShotResultInvalidScreen),
            ("screen", True, SEApplicationShotResultInvalidScreen),
            ("route", "orders", SEApplicationShotResultInvalidRoute),
            ("route", "", SEApplicationShotResultInvalidRoute),
            ("route", None, SEApplicationShotResultInvalidRoute),
            ("route", True, SEApplicationShotResultInvalidRoute),
            ("state", "  ", SEApplicationShotResultInvalidState),
            ("state", None, SEApplicationShotResultInvalidState),
            ("state", True, SEApplicationShotResultInvalidState),
            ("account", "", SEApplicationShotResultInvalidAccount),
            ("account", True, SEApplicationShotResultInvalidAccount),
            ("device", "", SEApplicationShotResultInvalidDevice),
            ("device", None, SEApplicationShotResultInvalidDevice),
            ("device", True, SEApplicationShotResultInvalidDevice),
            ("theme", "", SEApplicationShotResultInvalidTheme),
            ("theme", None, SEApplicationShotResultInvalidTheme),
            ("theme", True, SEApplicationShotResultInvalidTheme),
            ("outcome", "skipped", SEApplicationShotResultInvalidOutcome),
            ("outcome", "TAKEN", SEApplicationShotResultInvalidOutcome),
            ("outcome", "", SEApplicationShotResultInvalidOutcome),
            ("outcome", None, SEApplicationShotResultInvalidOutcome),
            ("outcome", True, SEApplicationShotResultInvalidOutcome),
            ("outcome", 1, SEApplicationShotResultInvalidOutcome),
            ("cause", "", SEApplicationShotResultInvalidCause),
            ("cause", "  ", SEApplicationShotResultInvalidCause),
            ("cause", True, SEApplicationShotResultInvalidCause),
            ("cause", 3, SEApplicationShotResultInvalidCause),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ApplicationShotResult.model_validate({**the_values(), field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ApplicationShotResult.model_validate({**the_values(), "colour": "red"})

    def test_round_trip(self) -> None:
        result = ApplicationShotResult.model_validate(
            {**the_values(), "account": "admin", "outcome": "failed", "cause": "The browser stopped."}
        )
        assert ApplicationShotResult.model_validate(result.model_dump(by_alias=True)) == result
        assert ApplicationShotResult.model_validate_json(result.model_dump_json(by_alias=True)) == result

    @pytest.mark.parametrize(
        "outcome",
        [
            ApplicationShotOutcome.FAILED,
            ApplicationShotOutcome.NOT_CAPTURED,
            ApplicationShotOutcome.NOT_REACHED,
            ApplicationShotOutcome.REFUSED,
        ],
    )
    def test_an_outcome_without_a_shot_needs_a_cause(self, outcome: ApplicationShotOutcome) -> None:
        with pytest.raises(SEApplicationShotResultInvalidCause):
            ApplicationShotResult.model_validate({**the_values(), "outcome": outcome.value})

    @pytest.mark.parametrize("outcome", list(ApplicationShotOutcome))
    def test_every_outcome_is_accepted_with_a_cause_or_as_a_shot(self, outcome: ApplicationShotOutcome) -> None:
        shot = outcome in (ApplicationShotOutcome.TAKEN, ApplicationShotOutcome.UNCHANGED)
        cause = None if shot else "No data."
        result = ApplicationShotResult.model_validate({**the_values(), "outcome": outcome.value, "cause": cause})
        assert (result.outcome, result.cause) == (outcome, cause)

    def test_the_keys_are_written_in_kebab_case_and_the_outcome_as_its_value(self) -> None:
        dumped = ApplicationShotResult.model_validate(the_values()).model_dump(mode="json", by_alias=True)
        assert set(dumped) == {*the_values(), "account", "cause"}
        assert dumped["outcome"] == "taken"

    def test_strings_are_stripped(self) -> None:
        values = {**the_values(), "account": "admin", "cause": "No data."}
        padded = {key: value if key == "outcome" else f" {value} " for key, value in values.items()}
        assert ApplicationShotResult.model_validate(padded) == ApplicationShotResult.model_validate(values)

    def test_the_model_is_frozen(self) -> None:
        result = ApplicationShotResult.model_validate(the_values())
        with pytest.raises(ValidationError):
            result.cause = "No data."

    @pytest.mark.parametrize(
        "exception",
        [
            SEApplicationShotResultInvalidAccount,
            SEApplicationShotResultInvalidCause,
            SEApplicationShotResultInvalidDevice,
            SEApplicationShotResultInvalidOutcome,
            SEApplicationShotResultInvalidPath,
            SEApplicationShotResultInvalidRoute,
            SEApplicationShotResultInvalidScreen,
            SEApplicationShotResultInvalidState,
            SEApplicationShotResultInvalidTheme,
        ],
    )
    def test_every_exception_is_an_error_of_the_model(
        self, exception: Type[SEInvalidApplicationShotResultException]
    ) -> None:
        assert issubclass(exception, SEInvalidApplicationShotResultException)
        assert issubclass(SEInvalidApplicationShotResultException, SEInvalidModelException)
