# Graph Report - gitlab

## Corpus Check
- 12 files · ~6,667 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 251 nodes · 416 edges · 23 communities (0 shown, 23 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitLabApi
- MergeRequestReader
- PipelineJobReader
- ProtectedBranchReader
- GitLabAccountReader
- GitLabAdapter

## God Nodes (most connected - your core abstractions)
1. `GitLabAdapter` - 43 edges
2. `GitLabApi` - 20 edges
3. `MergeRequestReader` - 12 edges
4. `PipelineJobReader` - 9 edges
5. `GitLabAccountReader` - 7 edges
6. `ProtectedBranchReader` - 7 edges
7. `Translate a GitLab user, as the REST API v4 answers it, into a ``GitAccount``.…` - 1 edges
8. `Create the reader. Args: logger (Optional[Logger]): The logger, one of the…` - 1 edges
9. `Translate one GitLab user into an account. Args: user (Dict[str, JsonValue]):…` - 1 edges
10. `Make calls to the GitLab REST API v4 with the standard library, using the token…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `GitLabAdapter` --uses--> `GitLabAccountReader`  [INFERRED]
  gitlab.py → account/account.py
- `MergeRequestReader` --uses--> `GitLabAccountReader`  [INFERRED]
  merge/request.py → account/account.py
- `GitLabAdapter` --uses--> `GitLabApi`  [INFERRED]
  gitlab.py → api/client.py
- `GitLabAdapter` --uses--> `MergeRequestReader`  [INFERRED]
  gitlab.py → merge/request.py
- `GitLabAdapter` --uses--> `PipelineJobReader`  [INFERRED]
  gitlab.py → pipeline/job.py

## Import Cycles
- None detected.

## Communities (23 total, 23 thin omitted)

## Knowledge Gaps
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitLabAdapter` connect `GitLabAdapter` to `gitlab.py`, `GitLabApi`, `MergeRequestReader`, `PipelineJobReader`, `Degradation`, `ProtectedBranchReader`, `GitLabAccountReader`, `._first`, `.find_pull_request`, `._object`, `.pipeline_files`, `.get_pull_request`, `.__init__`, `.current_account`, `.read_branch_protection`?**
  _High betweenness centrality (0.737) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `GitLabAdapter` (e.g. with `GitLabAccountReader` and `GitLabApi`) actually correct?**
  _`GitLabAdapter` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `gitlab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06868686868686869 - nodes in this community are weakly interconnected._
- **Why does `GitLabApi` connect `GitLabApi` to `gitlab.py`, `.__init__`, `GitLabAdapter`?**
  _High betweenness centrality (0.321) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `MergeRequestReader` (e.g. with `GitLabAdapter` and `GitLabAccountReader`) actually correct?**
  _`MergeRequestReader` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitLabApi` be split into smaller, more focused modules?**
  _Cohesion score 0.09041835357624832 - nodes in this community are weakly interconnected._
- **Why does `MergeRequestReader` connect `MergeRequestReader` to `gitlab.py`, `GitLabAccountReader`, `GitLabAdapter`?**
  _High betweenness centrality (0.164) - this node is a cross-community bridge._