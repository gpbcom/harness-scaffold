# Graph Report - git

## Corpus Check
- 28 files · ~16,476 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 647 nodes · 1141 edges · 59 communities (2 shown, 57 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 15 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- BitbucketApi
- GitHubClient
- BitbucketPullRequests
- BitbucketStatuses
- bug-report.yml
- feature-request.yml
- BitbucketAccounts
- GitHostAdapter
- BitbucketRestrictions
- BitbucketAdapter
- BranchPush
- GitHubAdapter
- HostResolver

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 48 edges
2. `GitHubAdapter` - 42 edges
3. `BitbucketAdapter` - 37 edges
4. `GitHubAnswer` - 28 edges
5. `BitbucketApi` - 27 edges
6. `GitHubClient` - 20 edges
7. `BitbucketPullRequests` - 18 edges
8. `BitbucketStatuses` - 12 edges
9. `BitbucketAccounts` - 9 edges
10. `BitbucketRestrictions` - 9 edges

## Surprising Connections (you probably didn't know these)
- `GitHubAdapter` --uses--> `BranchPush`  [INFERRED]
  github/github.py → push.py
- `BitbucketAdapter` --inherits--> `GitHostAdapter`  [EXTRACTED]
  bitbucket/bitbucket.py → host.py
- `GitHubAdapter` --inherits--> `GitHostAdapter`  [EXTRACTED]
  github/github.py → host.py
- `BitbucketAccounts` --uses--> `BitbucketApi`  [INFERRED]
  bitbucket/account/account.py → bitbucket/api/api.py
- `BitbucketAdapter` --uses--> `BitbucketAccounts`  [INFERRED]
  bitbucket/bitbucket.py → bitbucket/account/account.py

## Import Cycles
- None detected.

## Communities (59 total, 57 thin omitted)

### Community 8 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 9 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

## Knowledge Gaps
- **57 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `github.py`, `.current_account`, `.__init__`, `.describe`, `.approvals`, `.check_access`, `.check_status`, `Degradation`, `BitbucketAdapter`, `.create_issue`, `GitHubAdapter`, `.merge_pull_request`, `HostResolver`, `.set_branch_protection`, `.start_workflow`, `.push_branch`, `.pipeline_files`?**
  _High betweenness centrality (0.434) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitHubAdapter` (e.g. with `GitHubAnswer` and `GitHubClient`) actually correct?**
  _`GitHubAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `GitHubAdapter` connect `GitHubAdapter` to `GitHubAnswer`, `github.py`, `._start_workflow`, `GitHubClient`, `.list_branches`, `.read_branch_protection`, `Degradation`, `GitHostAdapter`, `BranchPush`, `.open_pull_request`, `._repository`, `.enable_automerge`, `.__init__`, `.pipeline_files`?**
  _High betweenness centrality (0.398) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `BitbucketAdapter` (e.g. with `BitbucketAccounts` and `BitbucketApi`) actually correct?**
  _`BitbucketAdapter` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `github.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08619777895293496 - nodes in this community are weakly interconnected._
- **Why does `BitbucketAdapter` connect `BitbucketAdapter` to `._push_branch`, `github.py`, `BitbucketApi`, `.read_branch_protection`, `BitbucketPullRequests`, `BitbucketStatuses`, `.check_status`, `Degradation`, `.create_issue`, `BitbucketAccounts`, `GitHostAdapter`, `BitbucketRestrictions`, `.approvals`, `.pipeline_files`, `.current_account`, `.follow_run`?**
  _High betweenness centrality (0.358) - this node is a cross-community bridge._