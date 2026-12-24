from __future__ import annotations

from typing import Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.model.module.adoption.step.option.exception import (
    SEAdoptOptionsInvalidAssumeYes,
    SEAdoptOptionsInvalidDryRun,
    SEInvalidAdoptOptionsException,
)
from hscaffold.model.module.adoption.step.option.option import AdoptOptions


class TestAdoptOptions:
    def test_defaults(self) -> None:
        options = AdoptOptions()
        assert options.assume_yes is False
        assert options.dry_run is False

    def test_full_valid_construction(self) -> None:
        options = AdoptOptions(assume_yes=True, dry_run=True)
        assert options.assume_yes is True
        assert options.dry_run is True

    def test_none_becomes_the_default(self) -> None:
        options = AdoptOptions.model_validate({"assume_yes": None, "dry_run": None})
        assert options == AdoptOptions()

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("assume_yes", "yes", SEAdoptOptionsInvalidAssumeYes),
            ("assume_yes", "", SEAdoptOptionsInvalidAssumeYes),
            ("assume_yes", 1, SEAdoptOptionsInvalidAssumeYes),
            ("assume_yes", 0, SEAdoptOptionsInvalidAssumeYes),
            ("dry_run", "true", SEAdoptOptionsInvalidDryRun),
            ("dry_run", "", SEAdoptOptionsInvalidDryRun),
            ("dry_run", 1, SEAdoptOptionsInvalidDryRun),
            ("dry_run", 0, SEAdoptOptionsInvalidDryRun),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Union[str, int], exception: Type[SEInvalidAdoptOptionsException]
    ) -> None:
        with pytest.raises(exception):
            AdoptOptions.model_validate({field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            AdoptOptions.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        options = AdoptOptions(assume_yes=True, dry_run=True)
        assert AdoptOptions.model_validate(options.model_dump()) == options
