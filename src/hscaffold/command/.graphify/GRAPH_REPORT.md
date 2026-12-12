# Graph Report - command

## Corpus Check
- 17 files · ~4,286 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 255 nodes · 320 edges · 19 communities (0 shown, 19 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `95529a80`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- .enforce
- hscaffold.py
- LifecycleCommand
- .interview
- CredentialsCommand
- .upgrade
- .init
- .doctor
- .uninstall
- .init
- SpecCommand

## God Nodes (most connected - your core abstractions)
1. `LifecycleCommand` - 15 edges
2. `HscaffoldCommand` - 14 edges
3. `RuleCommand` - 10 edges
4. `CredentialsCommand` - 8 edges
5. `DoctorCommand` - 7 edges
6. `InitCommand` - 7 edges
7. `InterviewCommand` - 7 edges
8. `UninstallCommand` - 7 edges
9. `UpgradeCommand` - 7 edges
10. `SpecInitCommand` - 6 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `CredentialsCommand`  [INFERRED]
  hscaffold.py → credential/credentials.py
- `HscaffoldCommand` --uses--> `InitCommand`  [INFERRED]
  hscaffold.py → init/init.py
- `HscaffoldCommand` --uses--> `InterviewCommand`  [INFERRED]
  hscaffold.py → interview/interview.py
- `HscaffoldCommand` --uses--> `RuleCommand`  [INFERRED]
  hscaffold.py → rule/rule.py
- `HscaffoldCommand` --uses--> `SpecCommand`  [INFERRED]
  hscaffold.py → spec/spec.py

## Import Cycles
- None detected.

## Communities (19 total, 19 thin omitted)

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HscaffoldCommand` connect `hscaffold.py` to `.enforce`, `.interview`, `CredentialsCommand`, `.upgrade`, `.init`, `.doctor`, `.uninstall`, `SpecCommand`, `._root`?**
  _High betweenness centrality (0.445) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `HscaffoldCommand` (e.g. with `CredentialsCommand` and `DoctorCommand`) actually correct?**
  _`HscaffoldCommand` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `.enforce` be split into smaller, more focused modules?**
  _Cohesion score 0.07661290322580645 - nodes in this community are weakly interconnected._
- **Why does `LifecycleCommand` connect `LifecycleCommand` to `.enforce`, `.interview`, `.upgrade`, `.init`, `.doctor`, `.uninstall`, `.init`?**
  _High betweenness centrality (0.316) - this node is a cross-community bridge._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.135632183908046 - nodes in this community are weakly interconnected._
- **Why does `RuleCommand` connect `.enforce` to `logging`, `hscaffold.py`, `LifecycleCommand`?**
  _High betweenness centrality (0.231) - this node is a cross-community bridge._
- **Should `hscaffold.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07977207977207977 - nodes in this community are weakly interconnected._