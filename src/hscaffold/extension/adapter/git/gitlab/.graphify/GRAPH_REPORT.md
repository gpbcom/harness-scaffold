# Graph Report - gitlab

## Corpus Check
- 6 files · ~5,425 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 203 nodes · 337 edges · 15 communities (0 shown, 15 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitLabReader
- GitLabApi
- GitLabAdapter

## God Nodes (most connected - your core abstractions)
1. `GitLabAdapter` - 40 edges
2. `GitLabReader` - 20 edges
3. `GitLabApi` - 15 edges
4. `Make calls to the GitLab REST API v4 with the standard library, using the token…` - 1 edges
5. `Create one client. Args: site (Optional[str]): The site, ``DEFAULT_SITE`` when…` - 1 edges
6. `Return the headers of every request. Args: token (str): The token. Returns:…` - 1 edges
7. `Return the reason GitLab gives for a refusal. Args: body (JsonValue): The…` - 1 edges
8. `Raise the error of an answer that is no success. Args: operation (str): The…` - 1 edges
9. `Build the path of the project, and of a resource below it. Args: operation…` - 1 edges
10. `Read one resource. Args: operation (str): The operation that calls. path (str):…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `GitLabAdapter` --uses--> `GitLabApi`  [INFERRED]
  gitlab.py → client/client.py
- `GitLabAdapter` --uses--> `GitLabReader`  [INFERRED]
  gitlab.py → reader/reader.py

## Import Cycles
- None detected.

## Communities (15 total, 15 thin omitted)

## Knowledge Gaps
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitLabAdapter` connect `GitLabAdapter` to `GitLabReader`, `gitlab.py`, `GitLabApi`, `Degradation`, `._object`, `.list_branches`, `.find_pull_request`, `.pipeline_files`, `.get_pull_request`, `.__init__`, `.current_account`?**
  _High betweenness centrality (0.726) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `GitLabAdapter` (e.g. with `GitLabApi` and `GitLabReader`) actually correct?**
  _`GitLabAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitLabReader` be split into smaller, more focused modules?**
  _Cohesion score 0.06845513413506013 - nodes in this community are weakly interconnected._
- **Why does `GitLabReader` connect `GitLabReader` to `gitlab.py`, `GitLabAdapter`?**
  _High betweenness centrality (0.378) - this node is a cross-community bridge._
- **Should `gitlab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08199643493761141 - nodes in this community are weakly interconnected._
- **Why does `GitLabApi` connect `GitLabApi` to `gitlab.py`, `GitLabAdapter`?**
  _High betweenness centrality (0.275) - this node is a cross-community bridge._
- **Should `GitLabApi` be split into smaller, more focused modules?**
  _Cohesion score 0.08374384236453201 - nodes in this community are weakly interconnected._