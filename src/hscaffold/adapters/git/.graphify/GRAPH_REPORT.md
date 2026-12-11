# Graph Report - git

## Corpus Check
- 7 files · ~2,335 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 142 nodes · 204 edges · 18 communities (0 shown, 18 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHostAdapter
- HostResolver

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 46 edges
2. `HostResolver` - 6 edges
3. `Interface of a Git host adapter (I-T03-01), with the logic every adapter…` - 1 edges
4. `Create the adapter. Args: config (GitConfig): The Git configuration. caller…` - 1 edges
5. `Push one branch. Called once the guard passes. Args: branch (str): The branch…` - 1 edges
6. `Delete one branch. Called once the guard passes. Args: name (str): The branch…` - 1 edges
7. `Merge one pull request. Called once the guard passes. Args: number (int): The…` - 1 edges
8. `Set the protection of one branch. Called once the guard passes. Args: branch…` - 1 edges
9. `Start one workflow. Called once the guard passes. Args: name (str): The…` - 1 edges
10. `Create one release. Called once the guard passes. Args: tag (str): The tag of…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `HostResolver` --uses--> `GitHostAdapter`  [INFERRED]
  host_resolver.py → git_host.py

## Import Cycles
- None detected.

## Communities (18 total, 18 thin omitted)

## Knowledge Gaps
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `git_host.py`, `Degradation`, `.merge_pull_request`, `HostResolver`, `.set_branch_protection`, `.start_workflow`, `.push_branch`, `.pipeline_files`, `.current_account`, `.__init__`, `.check_access`, `.create_issue`?**
  _High betweenness centrality (0.704) - this node is a cross-community bridge._
- **Should `git_host.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08923076923076922 - nodes in this community are weakly interconnected._
- **Why does `HostResolver` connect `HostResolver` to `git_host.py`, `GitHostAdapter`?**
  _High betweenness centrality (0.111) - this node is a cross-community bridge._
- **Should `Degradation` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Should `GitHostAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.13970588235294118 - nodes in this community are weakly interconnected._