# Graph Report - workflows

## Corpus Check
- 3 files · ~2,582 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 145 nodes · 173 edges · 11 communities
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- with
- merge
- gitflow.yml
- jobs
- freeze
- steps
- env
- typescript-pack
- keyring
- on
- checks

## God Nodes (most connected - your core abstractions)
1. `with` - 15 edges
2. `typescript-pack` - 9 edges
3. `keyring` - 9 edges
4. `checks` - 8 edges
5. `freeze` - 8 edges
6. `steps` - 8 edges
7. `jobs` - 7 edges
8. `steps` - 7 edges
9. `env` - 7 edges
10. `harness` - 7 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (11 total, 0 thin omitted)

### Community 0 - "with"
Cohesion: 0.14
Nodes (25): steps, steps, steps, scope, steps, name, runs-on, steps (+17 more)

### Community 1 - "merge"
Cohesion: 0.10
Nodes (20): concurrency, cancel-in-progress, group, jobs, merge, if, permissions, runs-on (+12 more)

### Community 2 - "gitflow.yml"
Cohesion: 0.11
Nodes (17): BASE, HEAD, TITLE, jobs, rules, name, on, pull_request (+9 more)

### Community 3 - "jobs"
Cohesion: 0.14
Nodes (13): concurrency, cancel-in-progress, group, if, name, needs, runs-on, timeout-minutes (+5 more)

### Community 4 - "freeze"
Cohesion: 0.18
Nodes (14): strategy, if, name, needs, runs-on, strategy, timeout-minutes, freeze (+6 more)

### Community 5 - "steps"
Cohesion: 0.17
Nodes (12): GH_TOKEN, HEAD_BRANCH, HEAD_SHA, RELEASE_TOKEN, REPO, steps, env, name (+4 more)

### Community 6 - "env"
Cohesion: 0.15
Nodes (12): BASE_REF, EVENT, HEAD_REF, HSCAFFOLD_FROZEN_BUILD, LABELS, checks, code, harness (+4 more)

### Community 7 - "typescript-pack"
Cohesion: 0.25
Nodes (8): HSCAFFOLD_NODE_PROJECTS, typescript-pack, env, if, name, needs, runs-on, timeout-minutes

### Community 8 - "keyring"
Cohesion: 0.25
Nodes (8): HSCAFFOLD_REAL_KEYRING, keyring, env, if, name, needs, runs-on, timeout-minutes

### Community 9 - "on"
Cohesion: 0.29
Nodes (7): on, pull_request, push, schedule, workflow_dispatch, branches, cron

### Community 10 - "checks"
Cohesion: 0.33
Nodes (6): if, name, needs, runs-on, timeout-minutes, checks

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `jobs` connect `jobs` to `with`, `freeze`, `typescript-pack`, `keyring`, `checks`?**
  _High betweenness centrality (0.209) - this node is a cross-community bridge._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.14 - nodes in this community are weakly interconnected._
- **Why does `scope` connect `with` to `jobs`, `env`?**
  _High betweenness centrality (0.088) - this node is a cross-community bridge._
- **Should `merge` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Should `gitflow.yml` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Should `jobs` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._