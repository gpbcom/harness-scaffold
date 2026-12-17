# Graph Report - github

## Corpus Check
- 8 files · ~7,337 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 278 nodes · 486 edges · 22 communities (2 shown, 20 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- GitHubClient
- bug-report.yml
- feature-request.yml
- GitHubAdapter

## God Nodes (most connected - your core abstractions)
1. `GitHubAdapter` - 41 edges
2. `GitHubAnswer` - 28 edges
3. `GitHubClient` - 20 edges
4. `body` - 5 edges
5. `attributes` - 5 edges
6. `body` - 5 edges
7. `attributes` - 5 edges
8. `options` - 3 edges
9. `options` - 3 edges
10. `validations` - 2 edges

## Surprising Connections (you probably didn't know these)
- `GitHubAdapter` --uses--> `GitHubClient`  [INFERRED]
  github.py → client/client.py
- `GitHubAdapter` --uses--> `GitHubAnswer`  [INFERRED]
  github.py → reader/reader.py

## Import Cycles
- None detected.

## Communities (22 total, 20 thin omitted)

### Community 3 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 4 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

## Knowledge Gaps
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHubAdapter` connect `GitHubAdapter` to `GitHubAnswer`, `GitHubClient`, `github.py`, `Degradation`, `.open_pull_request`, `._repository`, `._head_sha`, `.__init__`, `.enable_automerge`, `.pipeline_files`, `._start_workflow`, `.read_branch_protection`, `.ensure_label`, `.create_issue`?**
  _High betweenness centrality (0.549) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `GitHubAdapter` (e.g. with `GitHubClient` and `GitHubAnswer`) actually correct?**
  _`GitHubAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.07297726070861978 - nodes in this community are weakly interconnected._
- **Why does `GitHubAnswer` connect `GitHubAnswer` to `GitHubAdapter`, `github.py`, `.__init__`?**
  _High betweenness centrality (0.318) - this node is a cross-community bridge._
- **Should `GitHubClient` be split into smaller, more focused modules?**
  _Cohesion score 0.09581646423751687 - nodes in this community are weakly interconnected._
- **Why does `GitHubClient` connect `GitHubClient` to `GitHubAdapter`, `github.py`, `.__init__`?**
  _High betweenness centrality (0.263) - this node is a cross-community bridge._
- **Should `github.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08108108108108109 - nodes in this community are weakly interconnected._