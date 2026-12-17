from __future__ import annotations

# Standard library imports
from typing import ClassVar


class LinearQuery:
    """The GraphQL documents of the Linear adapter, one per operation of the wire protocol.

    Attributes:
        ISSUE_FIELDS_HEAD (ClassVar[str]): The scalar and single-object fields selected for every issue.
        ISSUE_FIELDS (ClassVar[str]): The fields of one issue read alone, with wide nested connections.
        ISSUE_LIST_FIELDS (ClassVar[str]): The fields of an issue in a page, with small nested connections.
        TEAM_LABELS (ClassVar[str]): Reads one page of the labels of a team.
        VIEWER (ClassVar[str]): Reads the account of the token.
        TEAM (ClassVar[str]): Reads a team by key, with its states and labels, and the organisation's URL key.
        ISSUES (ClassVar[str]): Reads one page of at most 50 issues of a team.
        ISSUE (ClassVar[str]): Reads one issue by id.
        ISSUE_CREATE (ClassVar[str]): Creates one issue.
        ISSUE_UPDATE (ClassVar[str]): Updates one issue.
        ISSUE_RELATION_CREATE (ClassVar[str]): Creates one relation between two issues.
        USERS (ClassVar[str]): Reads the users of the workspace.
        ISSUE_LABEL_CREATE (ClassVar[str]): Creates one label of a team.
        PROJECTS (ClassVar[str]): Reads the projects of the workspace.
        PROJECT_CREATE (ClassVar[str]): Creates one project.
        PROJECT_UPDATE (ClassVar[str]): Updates one project.
    """

    ISSUE_FIELDS_HEAD: ClassVar[str] = (
        "id identifier title description url priority "
        "state { id name type } assignee { id name displayName email } "
        "project { id name state } parent { id title } "
    )
    ISSUE_FIELDS: ClassVar[str] = (
        ISSUE_FIELDS_HEAD
        + "labels(first: 250) { nodes { id name } } "
        + "inverseRelations(first: 100) { nodes { type issue { id title } } }"
    )
    ISSUE_LIST_FIELDS: ClassVar[str] = (
        ISSUE_FIELDS_HEAD
        + "labels(first: 20) { nodes { id name } } "
        + "inverseRelations(first: 30) { nodes { type issue { id title } } }"
    )
    VIEWER: ClassVar[str] = "query Viewer { viewer { id name displayName email } }"
    TEAM: ClassVar[str] = (
        "query Team($key: String!) { organization { urlKey } "
        "teams(first: 1, filter: { key: { eq: $key } }) { nodes { id key name "
        "states(first: 100) { nodes { id name type } } "
        "labels(first: 100) { nodes { id name } pageInfo { hasNextPage endCursor } } } } }"
    )
    TEAM_LABELS: ClassVar[str] = (
        "query TeamLabels($id: String!, $after: String) { team(id: $id) { "
        "labels(first: 100, after: $after) { nodes { id name } pageInfo { hasNextPage endCursor } } } }"
    )
    ISSUES: ClassVar[str] = (
        "query Issues($teamId: ID!, $after: String) { "
        "issues(filter: { team: { id: { eq: $teamId } } }, first: 50, after: $after) { "
        "nodes { " + ISSUE_LIST_FIELDS + " } pageInfo { hasNextPage endCursor } } }"
    )
    ISSUE: ClassVar[str] = "query Issue($id: String!) { issue(id: $id) { " + ISSUE_FIELDS + " } }"
    ISSUE_CREATE: ClassVar[str] = (
        "mutation IssueCreate($input: IssueCreateInput!) { "
        "issueCreate(input: $input) { success issue { " + ISSUE_FIELDS + " } } }"
    )
    ISSUE_UPDATE: ClassVar[str] = (
        "mutation IssueUpdate($id: String!, $input: IssueUpdateInput!) { "
        "issueUpdate(id: $id, input: $input) { success issue { " + ISSUE_FIELDS + " } } }"
    )
    ISSUE_RELATION_CREATE: ClassVar[str] = (
        "mutation IssueRelationCreate($input: IssueRelationCreateInput!) { "
        "issueRelationCreate(input: $input) { success issueRelation { id type } } }"
    )
    USERS: ClassVar[str] = (
        "query Users($after: String) { users(first: 100, after: $after) { "
        "nodes { id name displayName email active } pageInfo { hasNextPage endCursor } } }"
    )
    ISSUE_LABEL_CREATE: ClassVar[str] = (
        "mutation IssueLabelCreate($input: IssueLabelCreateInput!) { "
        "issueLabelCreate(input: $input) { success issueLabel { id name } } }"
    )
    PROJECTS: ClassVar[str] = (
        "query Projects($after: String) { projects(first: 100, after: $after) { "
        "nodes { id name state } pageInfo { hasNextPage endCursor } } }"
    )
    PROJECT_CREATE: ClassVar[str] = (
        "mutation ProjectCreate($input: ProjectCreateInput!) { "
        "projectCreate(input: $input) { success project { id name state } } }"
    )
    PROJECT_UPDATE: ClassVar[str] = (
        "mutation ProjectUpdate($id: String!, $input: ProjectUpdateInput!) { "
        "projectUpdate(id: $id, input: $input) { success project { id name state } } }"
    )
