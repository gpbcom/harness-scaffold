from __future__ import annotations

# Standard library imports
from typing import Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile

SECTIONS = [
    ("comment-styles",),
    ("scan-patterns",),
    ("model-catalog", "anthropic"),
    ("model-catalog", "cursor"),
    ("model-catalog", "google"),
    ("model-catalog", "openai"),
    ("vendor-words",),
    ("interview-catalog", "functional"),
    ("interview-catalog", "technical"),
    ("interview-coverage", "simpleerp"),
    ("proposal-markers",),
    ("spec-kinds",),
    ("spec-tree-kinds",),
    ("spec-templates",),
    ("pack", "python", "hook-set"),
    ("pack", "python", "interview"),
    ("pack", "python", "rules"),
    ("pack", "typescript", "hook-set"),
    ("pack", "typescript", "interview"),
    ("pack", "typescript", "rules"),
    ("adapter", "ai", "antigravity", "templates"),
    ("adapter", "ai", "cursor", "templates"),
    ("adapter", "ai", "gemini", "templates"),
]


class TestSection:
    @pytest.mark.parametrize("keys", SECTIONS, ids="/".join)
    def test_each_section_of_the_shipped_file_is_present_and_not_empty(self, keys: Tuple[str, ...]) -> None:
        assert AppConfigFile().section(*keys)
