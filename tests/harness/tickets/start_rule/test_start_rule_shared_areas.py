from __future__ import annotations

from typing import List, Set

import pytest

from bootstrap_harness.tickets.start.start_rule import StartRule


class TestStartRuleSharedAreas:
    @pytest.mark.parametrize(
        ("mine", "theirs", "expected"),
        [
            ({"tests/extension/adapter/ai/gemini"}, {"tests/extension/adapter/ai/cursor"}, []),
            ({"src/hscaffold/extension/adapter/ai/gemini"}, {"src/hscaffold/extension/adapter/ai/antigravity"}, []),
            (
                {"tests/extension/adapter/ai"},
                {"tests/extension/adapter/ai/gemini"},
                ["tests/extension/adapter/ai/gemini"],
            ),
            (
                {"tests/extension/adapter/ai/gemini"},
                {"tests/extension/adapter/ai"},
                ["tests/extension/adapter/ai/gemini"],
            ),
            ({"backend/shared"}, {"backend/shared/erp-logging"}, ["backend/shared/erp-logging"]),
            ({"tests/extension/adapter/ai"}, {"tests/extension/adapter/aim"}, []),
            ({"docs"}, {"docs"}, ["docs"]),
            ({"*"}, {"docs"}, ["*", "docs"]),
        ],
    )
    def test_two_areas_overlap_when_one_is_the_other_or_a_folder_below_it(
        self, mine: Set[str], theirs: Set[str], expected: List[str]
    ) -> None:
        assert StartRule().shared_areas(mine, theirs) == expected
