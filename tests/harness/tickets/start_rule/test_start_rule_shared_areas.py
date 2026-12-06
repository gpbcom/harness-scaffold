from __future__ import annotations

from typing import List, Set

import pytest

from bootstrap_harness.tickets.start.start_rule import StartRule


class TestStartRuleSharedAreas:
    @pytest.mark.parametrize(
        ("mine", "theirs", "expected"),
        [
            ({"tests/adapters/ai/gemini"}, {"tests/adapters/ai/cursor"}, []),
            ({"src/hscaffold/adapters/ai/gemini"}, {"src/hscaffold/adapters/ai/antigravity"}, []),
            ({"tests/adapters/ai"}, {"tests/adapters/ai/gemini"}, ["tests/adapters/ai/gemini"]),
            ({"tests/adapters/ai/gemini"}, {"tests/adapters/ai"}, ["tests/adapters/ai/gemini"]),
            ({"backend/shared"}, {"backend/shared/erp-logging"}, ["backend/shared/erp-logging"]),
            ({"tests/adapters/ai"}, {"tests/adapters/aim"}, []),
            ({"docs"}, {"docs"}, ["docs"]),
            ({"*"}, {"docs"}, ["*", "docs"]),
        ],
    )
    def test_two_areas_overlap_when_one_is_the_other_or_a_folder_below_it(
        self, mine: Set[str], theirs: Set[str], expected: List[str]
    ) -> None:
        assert StartRule().shared_areas(mine, theirs) == expected
