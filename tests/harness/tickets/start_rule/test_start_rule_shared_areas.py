from __future__ import annotations

from typing import List, Set

import pytest

from bootstrap_harness.tickets.start.start_rule import StartRule


class TestStartRuleSharedAreas:
    @pytest.mark.parametrize(
        ("mine", "theirs", "expected"),
        [
            ({"tests/adapter/ai/gemini"}, {"tests/adapter/ai/cursor"}, []),
            ({"src/hscaffold/adapter/ai/gemini"}, {"src/hscaffold/adapter/ai/antigravity"}, []),
            ({"tests/adapter/ai"}, {"tests/adapter/ai/gemini"}, ["tests/adapter/ai/gemini"]),
            ({"tests/adapter/ai/gemini"}, {"tests/adapter/ai"}, ["tests/adapter/ai/gemini"]),
            ({"backend/shared"}, {"backend/shared/erp-logging"}, ["backend/shared/erp-logging"]),
            ({"tests/adapter/ai"}, {"tests/adapter/aim"}, []),
            ({"docs"}, {"docs"}, ["docs"]),
            ({"*"}, {"docs"}, ["*", "docs"]),
        ],
    )
    def test_two_areas_overlap_when_one_is_the_other_or_a_folder_below_it(
        self, mine: Set[str], theirs: Set[str], expected: List[str]
    ) -> None:
        assert StartRule().shared_areas(mine, theirs) == expected
