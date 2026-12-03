from __future__ import annotations

from types import NoneType
from typing import TypeAliasType, get_args, get_origin

from bootstrap_harness.models.json_types import JsonTypes


class TestJsonTypes:
    def test_value_and_object_are_type_aliases(self) -> None:
        assert isinstance(JsonTypes.Value, TypeAliasType)
        assert isinstance(JsonTypes.Object, TypeAliasType)

    def test_value_members_include_the_json_scalars(self) -> None:
        members = get_args(JsonTypes.Value.__value__)

        for scalar in (NoneType, bool, int, float, str):
            assert scalar in members

    def test_value_members_include_a_list_and_a_dict_of_the_alias_itself(self) -> None:
        members = get_args(JsonTypes.Value.__value__)
        lists = [member for member in members if get_origin(member) is list]
        dicts = [member for member in members if get_origin(member) is dict]

        assert len(lists) == 1
        assert get_args(lists[0]) == (JsonTypes.Value,)
        assert len(dicts) == 1
        assert get_args(dicts[0]) == (str, JsonTypes.Value)

    def test_object_is_a_dict_with_str_keys(self) -> None:
        target = JsonTypes.Object.__value__

        assert get_origin(target) is dict
        assert get_args(target)[0] is str
