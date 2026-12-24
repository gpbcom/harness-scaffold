from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class GitHubGraphqlModel(BaseModel):
    """Base of every model of a GitHub GraphQL answer, read and written in camelCase.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, reads by field name or by camelCase key and
            writes camelCase keys.

    Notes:
        - GitHub's GraphQL keys are camelCase on the wire, which is GitHub's format and not a file the engine reads or
          writes (D38 is about those), so the base maps snake_case fields to camelCase keys (``page_info`` to
          ``pageInfo``, ``projects_v2`` to ``projectsV2``, ``add_project_v2_item_by_id`` to ``addProjectV2ItemById``).
        - Extra keys are forbidden because each model mirrors the selection set of its documents exactly.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=to_camel,
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )
