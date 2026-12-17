# Graph Report - git

## Corpus Check
- 26 files · ~21,865 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 835 nodes · 1503 edges · 81 communities (2 shown, 79 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- GitLabReader
- PlainRepository
- GitLabApi
- BitbucketApi
- GitHubClient
- GitHostAdapter
- bug-report.yml
- feature-request.yml
- BitbucketReader
- PlainGitAdapter
- BitbucketAdapter
- GitLabAdapter
- GitHubAdapter

## God Nodes (most connected - your core abstractions)
1. `GitHostAdapter` - 50 edges
2. `GitHubAdapter` - 39 edges
3. `GitLabAdapter` - 38 edges
4. `PlainGitAdapter` - 38 edges
5. `BitbucketReader` - 34 edges
6. `BitbucketAdapter` - 33 edges
7. `GitHubAnswer` - 27 edges
8. `GitLabReader` - 19 edges
9. `PlainRepository` - 16 edges
10. `GitLabApi` - 14 edges

## Surprising Connections (you probably didn't know these)
- `BitbucketAdapter` --inherits--> `GitHostAdapter`  [EXTRACTED]
  bitbucket/bitbucket.py → host.py
- `GitHubAdapter` --inherits--> `GitHostAdapter`  [EXTRACTED]
  github/github.py → host.py
- `GitLabAdapter` --inherits--> `GitHostAdapter`  [EXTRACTED]
  gitlab/gitlab.py → host.py
- `PlainGitAdapter` --inherits--> `GitHostAdapter`  [EXTRACTED]
  plain/plain.py → host.py
- `BitbucketAdapter` --uses--> `BitbucketApi`  [INFERRED]
  bitbucket/bitbucket.py → bitbucket/client/client.py

## Import Cycles
- None detected.

## Communities (81 total, 79 thin omitted)

### Community 11 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 12 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

## Knowledge Gaps
- **79 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `gitlab.py`, `.start_workflow`, `.check_status`, `.delete_branch`, `._push_with_git`, `Degradation`, `GitHubAdapter`, `.push_branch`, `.set_branch_protection`, `.pipeline_files`, `PlainGitAdapter`, `BitbucketAdapter`, `.merge_pull_request`, `.current_account`, `.__init__`, `GitLabAdapter`?**
  _High betweenness centrality (0.449) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `BitbucketReader` (e.g. with `BitbucketAdapter` and `BitbucketApi`) actually correct?**
  _`BitbucketReader` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `BitbucketAdapter` connect `BitbucketAdapter` to `gitlab.py`, `BitbucketApi`, `GitHostAdapter`, `.pipeline_files`, `BitbucketReader`, `.current_account`, `.follow_run`, `._push_branch`, `.read_branch_protection`, `._degraded`, `Degradation`, `.check_status`, `.create_issue`?**
  _High betweenness centrality (0.252) - this node is a cross-community bridge._
- **Should `gitlab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12794612794612795 - nodes in this community are weakly interconnected._
- **Why does `PlainGitAdapter` connect `PlainGitAdapter` to `gitlab.py`, `.check_access`, `.check_status`, `.create_issue`, `PlainRepository`, `GitHostAdapter`, `.__init__`, `.pipeline_files`, `Degradation`, `.find_pull_request`, `.off`, `.follow_run`, `.read_branch_protection`?**
  _High betweenness centrality (0.217) - this node is a cross-community bridge._
- **Should `GitLabReader` be split into smaller, more focused modules?**
  _Cohesion score 0.06845513413506013 - nodes in this community are weakly interconnected._