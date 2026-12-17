# Graph Report - gitlab

## Corpus Check
- 10 files · ~6,667 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 249 nodes · 416 edges · 21 communities (0 shown, 21 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitLabApi
- MergeRequestReader
- PipelineJobReader
- ProtectedBranchReader
- GitLabAdapter
- GitLabAccountReader

## God Nodes (most connected - your core abstractions)
1. `GitLabAdapter` - 43 edges
2. `GitLabApi` - 20 edges
3. `MergeRequestReader` - 12 edges
4. `PipelineJobReader` - 9 edges
5. `ProtectedBranchReader` - 7 edges
6. `GitLabAccountReader` - 7 edges
7. `Make calls to the GitLab REST API v4 with the standard library, using the token…` - 1 edges
8. `Create one client. Args: site (Optional[str]): The site, ``DEFAULT_SITE`` when…` - 1 edges
9. `Log and build one Git host error. Args: error_type (type): The…` - 1 edges
10. `Read the token from the store, once. Args: operation (str): The operation that…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `GitLabAdapter` --uses--> `GitLabApi`  [INFERRED]
  gitlab.py → client/client.py
- `GitLabAdapter` --uses--> `PipelineJobReader`  [INFERRED]
  gitlab.py → reader/job.py
- `GitLabAdapter` --uses--> `ProtectedBranchReader`  [INFERRED]
  gitlab.py → reader/protection/protection.py
- `GitLabAdapter` --uses--> `GitLabAccountReader`  [INFERRED]
  gitlab.py → reader/reader.py
- `GitLabAdapter` --uses--> `MergeRequestReader`  [INFERRED]
  gitlab.py → reader/request.py

## Import Cycles
- None detected.

## Communities (21 total, 21 thin omitted)

## Knowledge Gaps
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitLabAdapter` connect `GitLabAdapter` to `gitlab.py`, `GitLabApi`, `MergeRequestReader`, `PipelineJobReader`, `Degradation`, `ProtectedBranchReader`, `._first`, `GitLabAccountReader`, `.find_pull_request`, `._object`, `.pipeline_files`, `.get_pull_request`, `.__init__`, `.current_account`, `.read_branch_protection`?**
  _High betweenness centrality (0.749) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `GitLabAdapter` (e.g. with `GitLabApi` and `PipelineJobReader`) actually correct?**
  _`GitLabAdapter` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `gitlab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06868686868686869 - nodes in this community are weakly interconnected._
- **Why does `GitLabApi` connect `GitLabApi` to `gitlab.py`, `.__init__`, `GitLabAdapter`?**
  _High betweenness centrality (0.326) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `MergeRequestReader` (e.g. with `GitLabAdapter` and `GitLabAccountReader`) actually correct?**
  _`MergeRequestReader` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitLabApi` be split into smaller, more focused modules?**
  _Cohesion score 0.09041835357624832 - nodes in this community are weakly interconnected._
- **Why does `MergeRequestReader` connect `MergeRequestReader` to `gitlab.py`, `GitLabAccountReader`, `GitLabAdapter`?**
  _High betweenness centrality (0.166) - this node is a cross-community bridge._