# Graph Report - plain

## Corpus Check
- 4 files · ~3,258 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 149 nodes · 234 edges · 20 communities (0 shown, 20 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- PlainRepository
- PlainGitAdapter

## God Nodes (most connected - your core abstractions)
1. `PlainGitAdapter` - 38 edges
2. `PlainRepository` - 16 edges
3. `Git host adapter for plain Git, with every hosting feature off (REQ-T03-05).…` - 1 edges
4. `Create the adapter. Args: config (GitConfig): The Git configuration. caller…` - 1 edges
5. `Resolve a branch name to its local ref, else to its remote ref. Args: name…` - 1 edges
6. `Resolve a branch name, or refuse when it is nowhere. Args: name (str): The…` - 1 edges
7. `Push one branch to the remote, when there is one. Args: branch (str): The…` - 1 edges
8. `Delete one branch on the remote, when there is one. Args: name (str): The…` - 1 edges
9. `Answer that merging a pull request is off. Args: number (int): The number of…` - 1 edges
10. `Answer that setting a branch protection is off. Args: branch (str): The branch.…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `PlainGitAdapter` --uses--> `PlainRepository`  [INFERRED]
  plain.py → repository/repository.py

## Import Cycles
- None detected.

## Communities (20 total, 20 thin omitted)

## Knowledge Gaps
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PlainGitAdapter` connect `PlainGitAdapter` to `PlainRepository`, `plain.py`, `.off`, `Degradation`, `.base_branch`, `.list_pull_requests`, `.__init__`, `.pipeline_files`, `.read_branch_protection`, `.current_account`, `.follow_run`, `.list_branches`, `.approvals`, `.check_status`, `.check_access`, `.create_issue`?**
  _High betweenness centrality (0.715) - this node is a cross-community bridge._
- **Should `PlainRepository` be split into smaller, more focused modules?**
  _Cohesion score 0.11904761904761904 - nodes in this community are weakly interconnected._
- **Why does `PlainRepository` connect `PlainRepository` to `plain.py`, `PlainGitAdapter`, `.__init__`?**
  _High betweenness centrality (0.401) - this node is a cross-community bridge._
- **Should `plain.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08547008547008547 - nodes in this community are weakly interconnected._