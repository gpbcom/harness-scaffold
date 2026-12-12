# Graph Report - commands

## Corpus Check
- 15 files · ~3,803 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 230 nodes · 284 edges · 18 communities (0 shown, 18 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 8 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- .enforce
- hscaffold.py
- LifecycleCommand
- .interview
- .upgrade
- .init
- .doctor
- .uninstall
- .init
- SpecCommand

## God Nodes (most connected - your core abstractions)
1. `LifecycleCommand` - 15 edges
2. `HscaffoldCommand` - 13 edges
3. `RuleCommand` - 10 edges
4. `DoctorCommand` - 7 edges
5. `InitCommand` - 7 edges
6. `InterviewCommand` - 7 edges
7. `UninstallCommand` - 7 edges
8. `UpgradeCommand` - 7 edges
9. `SpecInitCommand` - 6 edges
10. `SpecCommand` - 5 edges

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

- **Why does `HscaffoldCommand` connect `hscaffold.py` to `.enforce`, `.interview`, `.upgrade`, `.init`, `.doctor`, `.uninstall`, `SpecCommand`, `._root`?**
  _High betweenness centrality (0.395) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `HscaffoldCommand` (e.g. with `DoctorCommand` and `InitCommand`) actually correct?**
  _`HscaffoldCommand` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `.enforce` be split into smaller, more focused modules?**
  _Cohesion score 0.08620689655172414 - nodes in this community are weakly interconnected._
- **Why does `LifecycleCommand` connect `LifecycleCommand` to `.enforce`, `.interview`, `.upgrade`, `.init`, `.doctor`, `.uninstall`, `.init`?**
  _High betweenness centrality (0.366) - this node is a cross-community bridge._
- **Should `hscaffold.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08307692307692308 - nodes in this community are weakly interconnected._
- **Why does `RuleCommand` connect `.enforce` to `hscaffold.py`, `LifecycleCommand`, `rule.py`?**
  _High betweenness centrality (0.253) - this node is a cross-community bridge._
- **Should `LifecycleCommand` be split into smaller, more focused modules?**
  _Cohesion score 0.10952380952380952 - nodes in this community are weakly interconnected._