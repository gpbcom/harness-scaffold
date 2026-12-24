from __future__ import annotations

# Third-party imports
import pytest
from pydantic import BaseModel, JsonValue

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel


class TestGitHubGraphqlModel:
    def test_it_is_a_pydantic_model_with_no_field(self) -> None:
        assert issubclass(GitHubGraphqlModel, BaseModel)
        assert GitHubGraphqlModel.model_fields == {}

    @pytest.mark.parametrize(
        ("setting", "expected"),
        [
            ("extra", "forbid"),
            ("frozen", True),
            ("validate_by_alias", True),
            ("validate_by_name", True),
            ("serialize_by_alias", True),
        ],
    )
    def test_its_configuration_holds_the_setting(self, setting: str, expected: JsonValue) -> None:
        assert GitHubGraphqlModel.model_config.get(setting) == expected

    @pytest.mark.parametrize(
        ("name", "key"),
        [
            ("page_info", "pageInfo"),
            ("projects_v2", "projectsV2"),
            ("add_project_v2_item_by_id", "addProjectV2ItemById"),
        ],
    )
    def test_its_alias_generator_maps_a_field_name_to_the_camel_case_key(self, name: str, key: str) -> None:
        generator = GitHubGraphqlModel.model_config.get("alias_generator")

        assert callable(generator)
        assert generator(name) == key
