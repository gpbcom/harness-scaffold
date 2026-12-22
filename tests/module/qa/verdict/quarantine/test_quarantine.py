from __future__ import annotations

from typing import List

import pytest

from hscaffold.module.qa.verdict.quarantine.quarantine import ScriptQuarantine


class TestScriptQuarantine:
    def test_the_limits_are_two_flaky_runs_in_five(self) -> None:
        assert ScriptQuarantine.FLAKY_RUNS == 2
        assert ScriptQuarantine.WINDOW_RUNS == 5

    @pytest.mark.parametrize(
        ("history", "expected"),
        [
            ([], False),
            ([False, False, False, False, False], False),
            ([True], False),
            ([True, False, False, False, False], False),
            ([True, True], True),
            ([True, False, True, False, False], True),
            ([False, False, False, False, True, True], True),
            ([True, True, False, False, False, False], False),
            ([True, False, False, False, False, False, True], False),
            ([True, True, True, True, True], True),
        ],
    )
    def test_a_script_flaky_twice_in_its_last_five_runs_is_quarantined(
        self, history: List[bool], expected: bool
    ) -> None:
        assert ScriptQuarantine().quarantined(history) is expected
