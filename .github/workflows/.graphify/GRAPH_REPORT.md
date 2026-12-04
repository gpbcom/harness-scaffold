# Graph Report - workflows

## Corpus Check
- 3 files · ~1,806 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 100 nodes · 108 edges · 9 communities
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- freeze
- steps
- checks
- steps
- merge
- automerge.yml
- rules
- gitflow.yml
- on

## God Nodes (most connected - your core abstractions)
1. `with` - 8 edges
2. `steps` - 8 edges
3. `merge` - 6 edges
4. `permissions` - 6 edges
5. `steps` - 6 edges
6. `env` - 6 edges
7. `checks` - 6 edges
8. `freeze` - 6 edges
9. `matrix` - 5 edges
10. `steps` - 5 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (9 total, 0 thin omitted)

### Community 0 - "freeze"
Cohesion: 0.12
Nodes (15): concurrency, cancel-in-progress, group, name, runs-on, timeout-minutes, name, runs-on (+7 more)

### Community 1 - "steps"
Cohesion: 0.17
Nodes (16): steps, HSCAFFOLD_FROZEN_BUILD, steps, steps, env, id, if, name (+8 more)

### Community 2 - "checks"
Cohesion: 0.17
Nodes (13): name, runs-on, strategy, timeout-minutes, strategy, os, python, checks (+5 more)

### Community 3 - "steps"
Cohesion: 0.17
Nodes (12): GH_TOKEN, HEAD_BRANCH, HEAD_SHA, RELEASE_TOKEN, REPO, steps, env, name (+4 more)

### Community 4 - "merge"
Cohesion: 0.18
Nodes (11): merge, if, permissions, runs-on, timeout-minutes, permissions, checks, contents (+3 more)

### Community 5 - "automerge.yml"
Cohesion: 0.20
Nodes (9): concurrency, cancel-in-progress, group, jobs, name, on, workflow_run, types (+1 more)

### Community 6 - "rules"
Cohesion: 0.20
Nodes (10): BASE, HEAD, TITLE, rules, runs-on, steps, timeout-minutes, env (+2 more)

### Community 7 - "gitflow.yml"
Cohesion: 0.25
Nodes (7): jobs, name, on, pull_request, permissions, contents, types

### Community 8 - "on"
Cohesion: 0.50
Nodes (4): on, pull_request, push, branches

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `jobs` connect `freeze` to `checks`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Should `freeze` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Why does `freeze` connect `freeze` to `steps`, `checks`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Why does `merge` connect `merge` to `steps`, `automerge.yml`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._