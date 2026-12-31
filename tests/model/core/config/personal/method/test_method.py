from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.personal.method.exception import (
    SEPersonalMethodInvalidOverridesDir,
    SEPersonalMethodInvalidRules,
    SEPersonalMethodInvalidWorkflow,
)
from hscaffold.model.core.config.personal.method.method import PersonalMethod


class TestPersonalMethod:
    def test_defaults(self) -> None:
        method = PersonalMethod()
        assert method.workflow is None
        assert method.overrides_dir is None
        assert method.rules == []
        assert PersonalMethod.SECTION == "method"

    def test_full_valid_construction(self) -> None:
        method = PersonalMethod.model_validate(
            {
                "workflow": "my-pack",
                "overrides-dir": "~/.hscaffold/method",
                "rules": ["~/rules/r-1.yaml", "/home/ana/rules/r-2.yaml"],
            }
        )
        assert method.workflow == "my-pack"
        assert method.overrides_dir == "~/.hscaffold/method"
        assert method.rules == ["~/rules/r-1.yaml", "/home/ana/rules/r-2.yaml"]

    def test_none_becomes_the_default(self) -> None:
        method = PersonalMethod.model_validate({"workflow": None, "overrides-dir": None, "rules": None})
        assert method == PersonalMethod()
        assert method.rules == []

    @pytest.mark.parametrize("value", ["My-Pack", "my_pack", "-pack", "my pack", "", "   ", 7, True, ["pack"]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEPersonalMethodInvalidWorkflow):
            PersonalMethod.model_validate({"workflow": value})

    @pytest.mark.parametrize(
        "value",
        ["method", "./method", "../method", ".hscaffold/method", "C:method", "", "   ", 7, True, ["~/method"]],
    )
    def test_an_overrides_dir_that_is_not_absolute_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEPersonalMethodInvalidOverridesDir):
            PersonalMethod.model_validate({"overrides-dir": value})

    @pytest.mark.parametrize(
        "value",
        [
            ["rules/r-1.yaml"],
            ["./r-1.yaml"],
            ["r-1.yaml"],
            ["~/r-1.yml"],
            ["/home/ana/r-1.md"],
            ["/home/ana/r-1"],
            [""],
            ["   "],
            [7],
            [None],
            "~/r-1.yaml",
            {"rule": "~/r-1.yaml"},
            7,
            True,
        ],
    )
    def test_a_bad_rule_path_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEPersonalMethodInvalidRules):
            PersonalMethod.model_validate({"rules": value})

    @pytest.mark.parametrize(
        "value",
        [["~/r-1.yaml", "~/r-1.yaml"], ["/r/r-1.yaml", "  /r/r-1.yaml  "]],
    )
    def test_a_repeated_rule_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEPersonalMethodInvalidRules):
            PersonalMethod.model_validate({"rules": value})

    @pytest.mark.parametrize(
        "path",
        ["~", "~/.hscaffold/method", "/home/ana/method", "C:\\Users\\ana\\method", "D:/method"],
    )
    def test_a_home_posix_or_windows_overrides_dir_is_accepted(self, path: str) -> None:
        assert PersonalMethod.model_validate({"overrides-dir": path}).overrides_dir == path

    @pytest.mark.parametrize(
        "path",
        ["~/rules/r-1.yaml", "/home/ana/r-1.yaml", "C:\\Users\\ana\\r-1.yaml", "D:/rules/r-1.yaml"],
    )
    def test_a_home_posix_or_windows_rule_path_is_accepted(self, path: str) -> None:
        assert PersonalMethod.model_validate({"rules": [path]}).rules == [path]

    def test_the_values_are_stripped(self) -> None:
        method = PersonalMethod.model_validate(
            {"workflow": " my-pack ", "overrides-dir": " ~/method ", "rules": [" ~/r-1.yaml "]}
        )
        assert (method.workflow, method.overrides_dir, method.rules) == ("my-pack", "~/method", ["~/r-1.yaml"])

    def test_the_keys_are_kebab_case(self) -> None:
        dumped = PersonalMethod.model_validate({"overrides-dir": "~/method"}).model_dump()
        assert set(dumped) == {"workflow", "overrides-dir", "rules"}

    @pytest.mark.parametrize("key", ["overrides_dir", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as error:
            PersonalMethod.model_validate({key: "~/method"})
        assert f"method.{key}" in error.value.cause

    def test_a_method_with_no_key_set_is_empty(self) -> None:
        assert PersonalMethod().empty is True

    @pytest.mark.parametrize(
        "values",
        [{"workflow": "my-pack"}, {"overrides-dir": "~/method"}, {"rules": ["~/r-1.yaml"]}],
    )
    def test_a_method_with_any_key_set_is_not_empty(self, values: Dict[str, JsonValue]) -> None:
        assert PersonalMethod.model_validate(values).empty is False

    def test_round_trip(self) -> None:
        method = PersonalMethod.model_validate(
            {"workflow": "my-pack", "overrides-dir": "~/method", "rules": ["~/r-1.yaml"]}
        )
        dumped: Dict[str, JsonValue] = dict(method.model_dump())
        assert PersonalMethod.model_validate(dumped) == method
