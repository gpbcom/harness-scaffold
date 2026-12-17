# Graph Report - bitbucket

## Corpus Check
- 14 files · ~6,264 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 259 nodes · 424 edges · 26 communities (0 shown, 26 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 11 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- BitbucketApi
- BitbucketPullRequests
- BitbucketStatuses
- BitbucketAccounts
- BitbucketAdapter
- BitbucketRestrictions
- BitbucketBranches

## God Nodes (most connected - your core abstractions)
1. `BitbucketAdapter` - 37 edges
2. `BitbucketApi` - 27 edges
3. `BitbucketPullRequests` - 18 edges
4. `BitbucketStatuses` - 12 edges
5. `BitbucketAccounts` - 9 edges
6. `BitbucketRestrictions` - 9 edges
7. `BitbucketBranches` - 7 edges
8. `Git host adapter for Bitbucket Cloud (I-T03-01, REQ-T03-04). Attributes: ID…` - 1 edges
9. `Create the adapter. Args: config (GitConfig): The Git configuration. caller…` - 1 edges
10. `Build the degradation of one operation, with no network call. Args: operation…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `BitbucketAdapter` --uses--> `BitbucketApi`  [INFERRED]
  bitbucket.py → client/client.py
- `BitbucketAdapter` --uses--> `BitbucketBranches`  [INFERRED]
  bitbucket.py → reader/branch/branch.py
- `BitbucketAdapter` --uses--> `BitbucketPullRequests`  [INFERRED]
  bitbucket.py → reader/pull/pull.py
- `BitbucketAdapter` --uses--> `BitbucketAccounts`  [INFERRED]
  bitbucket.py → reader/reader.py
- `BitbucketAdapter` --uses--> `BitbucketRestrictions`  [INFERRED]
  bitbucket.py → reader/restriction/restriction.py

## Import Cycles
- None detected.

## Communities (26 total, 26 thin omitted)

## Knowledge Gaps
- **26 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `BitbucketAdapter` connect `BitbucketAdapter` to `bitbucket.py`, `BitbucketApi`, `BitbucketPullRequests`, `BitbucketStatuses`, `BitbucketAccounts`, `BitbucketRestrictions`, `._degraded`, `Degradation`, `BitbucketBranches`, `.pipeline_files`, `.current_account`, `.follow_run`, `.__init__`, `._push_branch`, `.read_branch_protection`, `.approvals`, `.check_status`?**
  _High betweenness centrality (0.535) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `BitbucketAdapter` (e.g. with `BitbucketApi` and `BitbucketBranches`) actually correct?**
  _`BitbucketAdapter` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `bitbucket.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08362369337979095 - nodes in this community are weakly interconnected._
- **Why does `BitbucketApi` connect `BitbucketApi` to `bitbucket.py`, `BitbucketPullRequests`, `BitbucketStatuses`, `BitbucketAccounts`, `BitbucketAdapter`, `BitbucketRestrictions`, `BitbucketBranches`, `.__init__`, `.__init__`?**
  _High betweenness centrality (0.397) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `BitbucketApi` (e.g. with `BitbucketAdapter` and `BitbucketBranches`) actually correct?**
  _`BitbucketApi` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `BitbucketApi` be split into smaller, more focused modules?**
  _Cohesion score 0.10160427807486631 - nodes in this community are weakly interconnected._
- **Why does `BitbucketPullRequests` connect `BitbucketPullRequests` to `bitbucket.py`, `BitbucketApi`, `BitbucketAdapter`?**
  _High betweenness centrality (0.230) - this node is a cross-community bridge._