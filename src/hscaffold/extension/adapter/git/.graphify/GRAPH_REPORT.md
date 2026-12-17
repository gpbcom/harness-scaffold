# Graph Report - git

## Corpus Check
- 39 files · ~26,090 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 970 nodes · 1761 edges · 88 communities (2 shown, 86 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 16 edges (avg confidence: 0.95)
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
- GitLabAdapter

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 47 edges
2. `GitLabAdapter` - 41 edges
3. `GitHubAdapter` - 40 edges
4. `PlainGitAdapter` - 38 edges
5. `BitbucketAdapter` - 37 edges
6. `BitbucketApi` - 27 edges
7. `GitHubAnswer` - 27 edges
8. `GitHubClient` - 19 edges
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

## Communities (88 total, 86 thin omitted)

### Community 12 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 13 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

## Knowledge Gaps
- **86 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `gitlab.py`, `.approvals`, `.check_access`, `.check_status`, `.set_branch_protection`, `GitLabAdapter`, `.create_issue`, `.start_workflow`, `.push_branch`, `.pipeline_files`, `Degradation`, `PlainGitAdapter`, `BitbucketAdapter`, `GitHubAdapter`, `.merge_pull_request`, `.current_account`, `.__init__`, `.describe`?**
  _High betweenness centrality (0.418) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GitLabAdapter` (e.g. with `PipelineJobReader` and `ProtectedBranchReader`) actually correct?**
  _`GitLabAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `gitlab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09117117117117117 - nodes in this community are weakly interconnected._
- **Why does `BitbucketAdapter` connect `BitbucketAdapter` to `gitlab.py`, `BitbucketApi`, `BitbucketPullRequests`, `BitbucketStatuses`, `.approvals`, `.pipeline_files`, `Degradation`, `.current_account`, `.follow_run`, `._push_branch`, `.read_branch_protection`, `BitbucketAccounts`, `BitbucketRestrictions`, `GitHostAdapter`, `.check_status`, `.create_issue`?**
  _High betweenness centrality (0.255) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `BitbucketAdapter` (e.g. with `BitbucketApi` and `BitbucketBranches`) actually correct?**
  _`BitbucketAdapter` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `GitLabAdapter` connect `GitLabAdapter` to `gitlab.py`, `.find_pull_request`, `._first`, `MergeRequestReader`, `PipelineJobReader`, `GitHostAdapter`, `._notes_of`, `.__init__`, `.read_branch_protection`, `._object`, `ProtectedBranchReader`, `.list_branches`, `._path`, `Degradation`?**
  _High betweenness centrality (0.216) - this node is a cross-community bridge._