# Graph Report - github

## Corpus Check
- 5 files · ~5,931 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 188 nodes · 427 edges · 12 communities (0 shown, 12 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubApiClient
- GitHubProjectAdapter

## God Nodes (most connected - your core abstractions)
1. `GitHubProjectAdapter` - 57 edges
2. `GitHubApiClient` - 20 edges
3. `Send the GraphQL and REST requests of the GitHub Projects adapter, and map…` - 1 edges
4. `Create the client, which sends nothing and reads no token. Args: graphql_url…` - 1 edges
5. `End a message from GitHub with a full stop. Args: message (str): The message.…` - 1 edges
6. `Read GitHub's ``message`` from an answer. Args: payload (JsonValue): The parsed…` - 1 edges
7. `Find the first GraphQL error of an answer. Args: payload (JsonValue): The…` - 1 edges
8. `Tell whether an answer is a rate limit, and how long to wait. Args: status…` - 1 edges
9. `Classify the HTTP status of an answer. Args: status (int): The HTTP status.…` - 1 edges
10. `Classify the ``errors`` list of a GraphQL answer. Args: payload (JsonValue):…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `GitHubProjectAdapter` --uses--> `GitHubApiClient`  [INFERRED]
  github.py → client/client.py

## Import Cycles
- None detected.

## Communities (12 total, 12 thin omitted)

## Knowledge Gaps
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHubProjectAdapter` connect `GitHubProjectAdapter` to `GitHubApiClient`, `._graphql`, `github.py`, `._obj`, `._text`, `._account`, `.__init__`, `.file_issue`?**
  _High betweenness centrality (0.666) - this node is a cross-community bridge._
- **Should `GitHubApiClient` be split into smaller, more focused modules?**
  _Cohesion score 0.0873015873015873 - nodes in this community are weakly interconnected._
- **Why does `GitHubApiClient` connect `GitHubApiClient` to `GitHubProjectAdapter`, `github.py`, `._obj`, `.__init__`?**
  _High betweenness centrality (0.368) - this node is a cross-community bridge._
- **Should `._graphql` be split into smaller, more focused modules?**
  _Cohesion score 0.12903225806451613 - nodes in this community are weakly interconnected._
- **Should `GitHubProjectAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.11904761904761904 - nodes in this community are weakly interconnected._
- **Should `github.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09333333333333334 - nodes in this community are weakly interconnected._
- **Should `._obj` be split into smaller, more focused modules?**
  _Cohesion score 0.13043478260869565 - nodes in this community are weakly interconnected._