# Graph Report - project

## Corpus Check
- 6 files · ~6,479 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 205 nodes · 456 edges · 11 communities (0 shown, 11 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubProjectAdapter
- GitHubApiClient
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
- `GitHubApiClient` --uses--> `QueryLibrary`  [INFERRED]
  api/client.py → query/library.py
- `GitHubProjectAdapter` --uses--> `GitHubApiClient`  [INFERRED]
  project.py → api/client.py

## Import Cycles
- None detected.

## Communities (11 total, 11 thin omitted)

## Knowledge Gaps
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHubProjectAdapter` connect `GitHubProjectAdapter` to `._obj`, `project.py`, `GitHubApiClient`, `JsonValue`, `._project`, `.__init__`?**
  _High betweenness centrality (0.650) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `GitHubApiClient` (e.g. with `QueryLibrary` and `GitHubProjectAdapter`) actually correct?**
  _`GitHubApiClient` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `._obj` be split into smaller, more focused modules?**
  _Cohesion score 0.09178743961352658 - nodes in this community are weakly interconnected._
- **Why does `GitHubApiClient` connect `GitHubApiClient` to `GitHubProjectAdapter`, `project.py`, `JsonValue`, `QueryLibrary`, `.__init__`?**
  _High betweenness centrality (0.426) - this node is a cross-community bridge._
- **Should `GitHubProjectAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.10037878787878787 - nodes in this community are weakly interconnected._
- **Why does `QueryLibrary` connect `QueryLibrary` to `project.py`, `GitHubApiClient`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._
- **Should `project.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08045977011494253 - nodes in this community are weakly interconnected._