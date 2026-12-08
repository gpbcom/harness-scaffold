# Graph Report - workflows

## Corpus Check
- 3 files · ~2,444 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 135 nodes · 156 edges · 10 communities
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- with
- merge
- gitflow.yml
- checks
- freeze
- steps
- scope
- typescript-pack
- on
- harness

## God Nodes (most connected - your core abstractions)
1. `with` - 14 edges
2. `typescript-pack` - 9 edges
3. `checks` - 8 edges
4. `freeze` - 8 edges
5. `steps` - 8 edges
6. `steps` - 7 edges
7. `env` - 7 edges
8. `harness` - 7 edges
9. `merge` - 6 edges
10. `permissions` - 6 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (10 total, 0 thin omitted)

### Community 0 - "with"
Cohesion: 0.12
Nodes (26): steps, BASE_REF, EVENT, HEAD_REF, HSCAFFOLD_FROZEN_BUILD, LABELS, steps, steps (+18 more)

### Community 1 - "merge"
Cohesion: 0.10
Nodes (20): concurrency, cancel-in-progress, group, jobs, merge, if, permissions, runs-on (+12 more)

### Community 2 - "gitflow.yml"
Cohesion: 0.11
Nodes (17): BASE, HEAD, TITLE, jobs, rules, name, on, pull_request (+9 more)

### Community 3 - "checks"
Cohesion: 0.14
Nodes (13): if, name, needs, runs-on, timeout-minutes, concurrency, cancel-in-progress, group (+5 more)

### Community 4 - "freeze"
Cohesion: 0.18
Nodes (13): strategy, if, name, needs, runs-on, strategy, timeout-minutes, freeze (+5 more)

### Community 5 - "steps"
Cohesion: 0.17
Nodes (12): GH_TOKEN, HEAD_BRANCH, HEAD_SHA, RELEASE_TOKEN, REPO, steps, env, name (+4 more)

### Community 6 - "scope"
Cohesion: 0.20
Nodes (10): scope, checks, code, harness, systems, upload, name, outputs (+2 more)

### Community 7 - "typescript-pack"
Cohesion: 0.25
Nodes (8): HSCAFFOLD_NODE_PROJECTS, typescript-pack, env, if, name, needs, runs-on, timeout-minutes

### Community 8 - "on"
Cohesion: 0.29
Nodes (7): on, pull_request, push, schedule, workflow_dispatch, branches, cron

### Community 9 - "harness"
Cohesion: 0.33
Nodes (6): if, name, needs, runs-on, timeout-minutes, harness

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `jobs` connect `checks` to `harness`, `freeze`, `scope`, `typescript-pack`?**
  _High betweenness centrality (0.187) - this node is a cross-community bridge._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.12307692307692308 - nodes in this community are weakly interconnected._
- **Why does `scope` connect `scope` to `with`, `checks`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Should `merge` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Should `gitflow.yml` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Should `checks` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._