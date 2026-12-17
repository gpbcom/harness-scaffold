# Graph Report - bitbucket

## Corpus Check
- 6 files · ~4,419 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 194 nodes · 313 edges · 20 communities (0 shown, 20 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- BitbucketReader
- BitbucketApi
- BitbucketAdapter

## God Nodes (most connected - your core abstractions)
1. `BitbucketReader` - 34 edges
2. `BitbucketAdapter` - 33 edges
3. `BitbucketApi` - 11 edges
4. `Git host adapter for Bitbucket Cloud (I-T03-01, REQ-T03-04). Attributes: ID…` - 1 edges
5. `Create the adapter. Args: config (GitConfig): The Git configuration. caller…` - 1 edges
6. `Build the degradation of one operation, with no network call. Args: operation…` - 1 edges
7. `Report that the API takes no push. Args: branch (str): The branch to push.…` - 1 edges
8. `Delete one branch. Args: name (str): The branch to delete. Returns:…` - 1 edges
9. `Merge one pull request. Args: number (int): The number of the pull request.…` - 1 edges
10. `Write the restrictions of one branch. Args: branch (str): The branch. rules…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `BitbucketAdapter` --uses--> `BitbucketApi`  [INFERRED]
  bitbucket.py → client/client.py
- `BitbucketAdapter` --uses--> `BitbucketReader`  [INFERRED]
  bitbucket.py → reader/reader.py
- `BitbucketReader` --uses--> `BitbucketApi`  [INFERRED]
  reader/reader.py → client/client.py

## Import Cycles
- None detected.

## Communities (20 total, 20 thin omitted)

## Knowledge Gaps
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `BitbucketReader` connect `BitbucketReader` to `bitbucket.py`, `BitbucketApi`, `JsonValue`, `BitbucketAdapter`, `._restrictions_of`, `.branches`?**
  _High betweenness centrality (0.572) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `BitbucketReader` (e.g. with `BitbucketAdapter` and `BitbucketApi`) actually correct?**
  _`BitbucketReader` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `BitbucketReader` be split into smaller, more focused modules?**
  _Cohesion score 0.08414634146341464 - nodes in this community are weakly interconnected._
- **Why does `BitbucketAdapter` connect `BitbucketAdapter` to `BitbucketReader`, `bitbucket.py`, `BitbucketApi`, `.list_pull_requests`, `._degraded`, `Degradation`, `.pipeline_files`, `.current_account`, `.follow_run`, `._push_branch`, `.read_branch_protection`, `.check_access`, `.create_issue`?**
  _High betweenness centrality (0.568) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `BitbucketAdapter` (e.g. with `BitbucketApi` and `BitbucketReader`) actually correct?**
  _`BitbucketAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `bitbucket.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10846560846560846 - nodes in this community are weakly interconnected._
- **Why does `BitbucketApi` connect `BitbucketApi` to `BitbucketReader`, `bitbucket.py`, `BitbucketAdapter`?**
  _High betweenness centrality (0.179) - this node is a cross-community bridge._