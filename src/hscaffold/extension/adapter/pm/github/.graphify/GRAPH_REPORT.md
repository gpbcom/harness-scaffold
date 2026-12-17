# Graph Report - github

## Corpus Check
- 6 files · ~6,481 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 205 nodes · 456 edges · 12 communities (0 shown, 12 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubApiClient
- GitHubProjectAdapter
- QueryLibrary

## God Nodes (most connected - your core abstractions)
1. `GitHubProjectAdapter` - 57 edges
2. `GitHubApiClient` - 20 edges
3. `QueryLibrary` - 9 edges
4. `Send the GraphQL and REST requests of the GitHub Projects adapter, and map…` - 1 edges
5. `Create the client, which sends nothing and reads no token. Args: graphql_url…` - 1 edges
6. `End a message from GitHub with a full stop. Args: message (str): The message.…` - 1 edges
7. `Read GitHub's ``message`` from an answer. Args: payload (JsonValue): The parsed…` - 1 edges
8. `Parse the body of an answer. Args: text (str): The body. Returns: JsonValue:…` - 1 edges
9. `Find the first GraphQL error of an answer. Args: payload (JsonValue): The…` - 1 edges
10. `Tell whether an answer is a rate limit, and how long to wait. Args: status…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `GitHubProjectAdapter` --uses--> `GitHubApiClient`  [INFERRED]
  github.py → client/client.py
- `GitHubApiClient` --uses--> `QueryLibrary`  [INFERRED]
  client/client.py → client/query/library.py

## Import Cycles
- None detected.

## Communities (12 total, 12 thin omitted)

## Knowledge Gaps
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHubProjectAdapter` connect `GitHubProjectAdapter` to `._graphql`, `github.py`, `GitHubApiClient`, `._obj`, `._project`, `._api`, `.__init__`?**
  _High betweenness centrality (0.650) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `GitHubApiClient` (e.g. with `QueryLibrary` and `GitHubProjectAdapter`) actually correct?**
  _`GitHubApiClient` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `._graphql` be split into smaller, more focused modules?**
  _Cohesion score 0.10952380952380952 - nodes in this community are weakly interconnected._
- **Why does `GitHubApiClient` connect `GitHubApiClient` to `github.py`, `GitHubProjectAdapter`, `QueryLibrary`, `._api`, `.__init__`?**
  _High betweenness centrality (0.426) - this node is a cross-community bridge._
- **Should `github.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08045977011494253 - nodes in this community are weakly interconnected._
- **Why does `QueryLibrary` connect `QueryLibrary` to `github.py`, `GitHubApiClient`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._
- **Should `GitHubApiClient` be split into smaller, more focused modules?**
  _Cohesion score 0.12413793103448276 - nodes in this community are weakly interconnected._