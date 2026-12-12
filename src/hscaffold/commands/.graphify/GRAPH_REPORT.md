# Graph Report - commands

## Corpus Check
- 15 files · ~3,803 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 230 nodes · 285 edges · 18 communities (0 shown, 18 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- hscaffold.py
- LifecycleCommand
- .interview
- .upgrade
- .init
- .doctor
- .uninstall
- .init
- RuleCommand
- SpecCommand

## God Nodes (most connected - your core abstractions)
1. `LifecycleCommand` - 15 edges
2. `HscaffoldCommand` - 13 edges
3. `RuleCommand` - 10 edges
4. `DoctorCommand` - 7 edges
5. `InitCommand` - 7 edges
6. `InterviewCommand` - 7 edges
7. `SpecInitCommand` - 7 edges
8. `UninstallCommand` - 7 edges
9. `UpgradeCommand` - 7 edges
10. `SpecCommand` - 6 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `InitCommand`  [INFERRED]
  hscaffold.py → init/init.py
- `HscaffoldCommand` --uses--> `InterviewCommand`  [INFERRED]
  hscaffold.py → interviews/interview.py
- `HscaffoldCommand` --uses--> `RuleCommand`  [INFERRED]
  hscaffold.py → rules/rule.py
- `HscaffoldCommand` --uses--> `SpecCommand`  [INFERRED]
  hscaffold.py → specs/spec.py
- `InitCommand` --inherits--> `LifecycleCommand`  [EXTRACTED]
  init/init.py → lifecycle.py

## Import Cycles
- None detected.

## Communities (18 total, 18 thin omitted)

## Knowledge Gaps
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HscaffoldCommand` connect `hscaffold.py` to `.interview`, `.upgrade`, `.init`, `.doctor`, `.uninstall`, `RuleCommand`, `SpecCommand`, `._root`?**
  _High betweenness centrality (0.389) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `HscaffoldCommand` (e.g. with `DoctorCommand` and `InitCommand`) actually correct?**
  _`HscaffoldCommand` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `hscaffold.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08307692307692308 - nodes in this community are weakly interconnected._
- **Why does `LifecycleCommand` connect `LifecycleCommand` to `.interview`, `.upgrade`, `.init`, `.doctor`, `.uninstall`, `.init`, `RuleCommand`?**
  _High betweenness centrality (0.354) - this node is a cross-community bridge._
- **Should `.enforce` be split into smaller, more focused modules?**
  _Cohesion score 0.11255411255411256 - nodes in this community are weakly interconnected._
- **Why does `RuleCommand` connect `RuleCommand` to `hscaffold.py`, `.enforce`, `LifecycleCommand`?**
  _High betweenness centrality (0.250) - this node is a cross-community bridge._
- **Should `LifecycleCommand` be split into smaller, more focused modules?**
  _Cohesion score 0.10952380952380952 - nodes in this community are weakly interconnected._