# Graph Report - git

## Corpus Check
- 15 files · ~10,212 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 419 nodes · 717 edges · 36 communities (2 shown, 34 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- GitHubClient
- GitHostAdapter
- bug-report.yml
- feature-request.yml
- BranchPush
- GitHubAdapter
- HostResolver

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 47 edges
2. `GitHubAdapter` - 42 edges
3. `GitHubAnswer` - 28 edges
4. `GitHubClient` - 20 edges
5. `BranchPush` - 7 edges
6. `HostResolver` - 6 edges
7. `body` - 5 edges
8. `attributes` - 5 edges
9. `body` - 5 edges
10. `attributes` - 5 edges

## Surprising Connections (you probably didn't know these)
- `GitHubAdapter` --uses--> `BranchPush`  [INFERRED]
  github/github.py → push.py
- `GitHubAdapter` --inherits--> `GitHostAdapter`  [EXTRACTED]
  github/github.py → host.py
- `GitHubAdapter` --uses--> `GitHubAnswer`  [INFERRED]
  github/github.py → github/answer/answer.py
- `GitHubAdapter` --uses--> `GitHubClient`  [INFERRED]
  github/github.py → github/client/client.py
- `HostResolver` --uses--> `GitHostAdapter`  [INFERRED]
  host_resolver.py → host.py

## Import Cycles
- None detected.

## Communities (36 total, 34 thin omitted)

### Community 6 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 7 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

## Knowledge Gaps
- **34 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHubAdapter` connect `GitHubAdapter` to `GitHubAnswer`, `github.py`, `GitHubClient`, `Degradation`, `GitHostAdapter`, `BranchPush`, `.open_pull_request`, `._repository`, `.enable_automerge`, `.__init__`, `.pipeline_files`, `._start_workflow`, `.list_branches`, `.read_branch_protection`?**
  _High betweenness centrality (0.580) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitHubAdapter` (e.g. with `GitHubAnswer` and `GitHubClient`) actually correct?**
  _`GitHubAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `GitHostAdapter` connect `GitHostAdapter` to `github.py`, `Degradation`, `GitHubAdapter`, `.merge_pull_request`, `HostResolver`, `.set_branch_protection`, `.start_workflow`, `.push_branch`, `.create_issue`, `.pipeline_files`, `.current_account`, `.__init__`, `.approvals`, `.check_status`?**
  _High betweenness centrality (0.390) - this node is a cross-community bridge._
- **Should `github.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07738095238095238 - nodes in this community are weakly interconnected._
- **Why does `GitHubAnswer` connect `GitHubAnswer` to `github.py`, `GitHubAdapter`?**
  _High betweenness centrality (0.239) - this node is a cross-community bridge._
- **Should `GitHubClient` be split into smaller, more focused modules?**
  _Cohesion score 0.080338266384778 - nodes in this community are weakly interconnected._