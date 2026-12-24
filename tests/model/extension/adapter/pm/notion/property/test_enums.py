from __future__ import annotations

# First-party imports
from hscaffold.model.extension.adapter.pm.notion.property.enums import NotionPropertyKind


class TestEnums:
    def test_the_notion_property_kinds_are_sorted_members_with_kebab_case_values(self) -> None:
        assert [(member.name, member.value) for member in NotionPropertyKind] == [
            ("MULTI_SELECT", "multi-select"),
            ("PEOPLE", "people"),
            ("RELATION", "relation"),
            ("SELECT", "select"),
            ("STATUS", "status"),
            ("TITLE", "title"),
        ]
