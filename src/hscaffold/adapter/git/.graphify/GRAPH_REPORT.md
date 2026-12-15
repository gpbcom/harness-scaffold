# Graph Report - git

## Corpus Check
- 42 files · ~26,401 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 987 nodes · 1788 edges · 90 communities (2 shown, 88 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 19 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- BitbucketApi
- GitHubClient
- GitLabApi
- BitbucketPullRequests
- MergeRequestReader
- PlainRepository
- BitbucketStatuses
- PipelineJobReader
- bug-report.yml
- feature-request.yml
- BitbucketAccounts
- PlainGitAdapter
- GitHostAdapter
- BitbucketRestrictions
- BitbucketAdapter
- GitHubAdapter
- BranchPush
- ProtectedBranchReader
- HostResolver
- GitLabAdapter

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 50 edges
2. `GitHubAdapter` - 42 edges
3. `GitLabAdapter` - 41 edges
4. `PlainGitAdapter` - 38 edges
5. `BitbucketAdapter` - 37 edges
6. `GitHubAnswer` - 28 edges
7. `BitbucketApi` - 27 edges
8. `GitHubClient` - 20 edges
9. `GitLabApi` - 19 edges
10. `BitbucketPullRequests` - 18 edges

## Surprising Connections (you probably didn't know these)
- `GitHubAdapter` --uses--> `BranchPush`  [INFERRED]
  github/github.py → push.py
- `BitbucketAdapter` --inherits--> `GitHostAdapter`  [EXTRACTED]
  bitbucket/bitbucket.py → host.py
- `GitHubAdapter` --inherits--> `GitHostAdapter`  [EXTRACTED]
  github/github.py → host.py
- `GitLabAdapter` --inherits--> `GitHostAdapter`  [EXTRACTED]
  gitlab/gitlab.py → host.py
- `PlainGitAdapter` --inherits--> `GitHostAdapter`  [EXTRACTED]
  plain/plain.py → host.py

## Import Cycles
- None detected.

## Communities (90 total, 88 thin omitted)

### Community 13 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 14 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

## Knowledge Gaps
- **88 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `gitlab.py`, `.describe`, `.approvals`, `.check_status`, `GitLabAdapter`, `.start_workflow`, `.push_branch`, `.set_branch_protection`, `Degradation`, `.check_caller`, `.pipeline_files`, `PlainGitAdapter`, `BitbucketAdapter`, `GitHubAdapter`, `.merge_pull_request`, `.current_account`, `.__init__`, `HostResolver`?**
  _High betweenness centrality (0.490) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitHubAdapter` (e.g. with `GitHubAnswer` and `GitHubClient`) actually correct?**
  _`GitHubAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `gitlab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08691308691308691 - nodes in this community are weakly interconnected._
- **Why does `GitHubAdapter` connect `GitHubAdapter` to `gitlab.py`, `GitHubAnswer`, `.enable_automerge`, `GitHubClient`, `.__init__`, `Degradation`, `.pipeline_files`, `GitHostAdapter`, `._start_workflow`, `.list_branches`, `.read_branch_protection`, `BranchPush`, `.open_pull_request`, `._repository`?**
  _High betweenness centrality (0.282) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitLabAdapter` (e.g. with `MergeRequestReader` and `PipelineJobReader`) actually correct?**
  _`GitLabAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `BitbucketAdapter` connect `BitbucketAdapter` to `gitlab.py`, `.create_issue`, `BitbucketApi`, `BitbucketPullRequests`, `BitbucketStatuses`, `.approvals`, `.pipeline_files`, `Degradation`, `BitbucketAccounts`, `.current_account`, `.follow_run`, `._push_branch`, `.read_branch_protection`, `BitbucketRestrictions`, `GitHostAdapter`, `.check_status`?**
  _High betweenness centrality (0.257) - this node is a cross-community bridge._