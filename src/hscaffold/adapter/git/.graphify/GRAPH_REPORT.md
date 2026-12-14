# Graph Report - git

## Corpus Check
- 39 files · ~23,143 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 863 nodes · 1554 edges · 78 communities (2 shown, 76 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 18 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- BitbucketApi
- GitHubClient
- GitLabApi
- BitbucketPullRequests
- MergeRequestReader
- BitbucketStatuses
- PipelineJobReader
- bug-report.yml
- feature-request.yml
- BitbucketAccounts
- GitHostAdapter
- BitbucketRestrictions
- BitbucketAdapter
- BranchPush
- GitHubAdapter
- ProtectedBranchReader
- HostResolver
- GitLabAdapter

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 49 edges
2. `GitHubAdapter` - 42 edges
3. `GitLabAdapter` - 41 edges
4. `BitbucketAdapter` - 37 edges
5. `GitHubAnswer` - 28 edges
6. `BitbucketApi` - 27 edges
7. `GitHubClient` - 20 edges
8. `GitLabApi` - 19 edges
9. `BitbucketPullRequests` - 18 edges
10. `BitbucketStatuses` - 12 edges

## Surprising Connections (you probably didn't know these)
- `GitHubAdapter` --uses--> `BranchPush`  [INFERRED]
  github/github.py → push.py
- `BitbucketAdapter` --inherits--> `GitHostAdapter`  [EXTRACTED]
  bitbucket/bitbucket.py → host.py
- `GitHubAdapter` --inherits--> `GitHostAdapter`  [EXTRACTED]
  github/github.py → host.py
- `GitLabAdapter` --inherits--> `GitHostAdapter`  [EXTRACTED]
  gitlab/gitlab.py → host.py
- `BitbucketAccounts` --uses--> `BitbucketApi`  [INFERRED]
  bitbucket/account/account.py → bitbucket/api/api.py

## Import Cycles
- None detected.

## Communities (78 total, 76 thin omitted)

### Community 11 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 12 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

## Knowledge Gaps
- **76 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `gitlab.py`, `GitLabAdapter`, `.set_branch_protection`, `.start_workflow`, `.push_branch`, `HostResolver`, `.pipeline_files`, `Degradation`, `BitbucketAdapter`, `GitHubAdapter`, `.current_account`, `.merge_pull_request`, `.__init__`, `.describe`, `.approvals`, `.check_access`, `.check_status`, `.create_issue`?**
  _High betweenness centrality (0.441) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitHubAdapter` (e.g. with `GitHubAnswer` and `GitHubClient`) actually correct?**
  _`GitHubAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `gitlab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08552388004442799 - nodes in this community are weakly interconnected._
- **Why does `GitHubAdapter` connect `GitHubAdapter` to `gitlab.py`, `GitHubAnswer`, `.__init__`, `GitHubClient`, `.pipeline_files`, `Degradation`, `._start_workflow`, `.list_branches`, `.read_branch_protection`, `GitHostAdapter`, `BranchPush`, `.open_pull_request`, `._repository`, `.enable_automerge`?**
  _High betweenness centrality (0.308) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitLabAdapter` (e.g. with `MergeRequestReader` and `PipelineJobReader`) actually correct?**
  _`GitLabAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `BitbucketAdapter` connect `BitbucketAdapter` to `gitlab.py`, `BitbucketApi`, `.approvals`, `.pipeline_files`, `BitbucketPullRequests`, `BitbucketStatuses`, `.current_account`, `Degradation`, `.follow_run`, `._push_branch`, `.read_branch_protection`, `BitbucketAccounts`, `GitHostAdapter`, `BitbucketRestrictions`, `.check_status`, `.create_issue`?**
  _High betweenness centrality (0.278) - this node is a cross-community bridge._