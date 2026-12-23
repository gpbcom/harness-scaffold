from __future__ import annotations

from hscaffold.model.module.adoption.screen.enums import ScreenOrigin


class TestEnums:
    def test_screen_origin_members_and_values(self) -> None:
        assert {member.name: member.value for member in ScreenOrigin} == {"LINK": "link", "ROUTE": "route"}

    def test_screen_origin_values_are_unique(self) -> None:
        assert len({member.value for member in ScreenOrigin}) == len(list(ScreenOrigin))
