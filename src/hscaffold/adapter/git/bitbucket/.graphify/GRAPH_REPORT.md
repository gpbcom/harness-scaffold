# Graph Report - bitbucket

## Corpus Check
- 14 files · ~6,264 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 259 nodes · 424 edges · 25 communities (0 shown, 25 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 11 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- BitbucketPullRequests
- BitbucketApi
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
8. `Read the account behind the Bitbucket token, look others up and check the…` - 1 edges
9. `Create the accounts of one client. Args: api (BitbucketApi): The client of the…` - 1 edges
10. `Map a Bitbucket user to an account. Args: raw (JsonValue): The user, as the API…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `BitbucketAccounts` --uses--> `BitbucketApi`  [INFERRED]
  account/account.py → api/api.py
- `BitbucketAdapter` --uses--> `BitbucketAccounts`  [INFERRED]
  bitbucket.py → account/account.py
- `BitbucketAdapter` --uses--> `BitbucketApi`  [INFERRED]
  bitbucket.py → api/api.py
- `BitbucketBranches` --uses--> `BitbucketApi`  [INFERRED]
  branch/branch.py → api/api.py
- `BitbucketPullRequests` --uses--> `BitbucketApi`  [INFERRED]
  pull/pull.py → api/api.py

## Import Cycles
- None detected.

## Communities (25 total, 25 thin omitted)

## Knowledge Gaps
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `BitbucketAdapter` connect `BitbucketAdapter` to `bitbucket.py`, `BitbucketPullRequests`, `BitbucketApi`, `BitbucketStatuses`, `BitbucketAccounts`, `BitbucketRestrictions`, `._degraded`, `Degradation`, `BitbucketBranches`, `.pipeline_files`, `.current_account`, `.follow_run`, `.__init__`, `._push_branch`, `.read_branch_protection`, `.approvals`, `.check_status`?**
  _High betweenness centrality (0.535) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `BitbucketAdapter` (e.g. with `BitbucketAccounts` and `BitbucketApi`) actually correct?**
  _`BitbucketAdapter` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `bitbucket.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08362369337979095 - nodes in this community are weakly interconnected._
- **Why does `BitbucketApi` connect `BitbucketApi` to `bitbucket.py`, `BitbucketPullRequests`, `BitbucketStatuses`, `BitbucketAccounts`, `BitbucketAdapter`, `BitbucketRestrictions`, `BitbucketBranches`, `.__init__`?**
  _High betweenness centrality (0.397) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `BitbucketApi` (e.g. with `BitbucketAccounts` and `BitbucketAdapter`) actually correct?**
  _`BitbucketApi` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `BitbucketPullRequests` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Why does `BitbucketPullRequests` connect `BitbucketPullRequests` to `bitbucket.py`, `BitbucketApi`, `BitbucketAdapter`?**
  _High betweenness centrality (0.230) - this node is a cross-community bridge._