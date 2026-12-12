# Graph Report - commands

## Corpus Check
- 12 files · ~3,273 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 200 nodes · 246 edges · 14 communities (0 shown, 14 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- .enforce
- LifecycleCommand
- .interview
- HscaffoldCommand
- .upgrade
- .init
- .doctor
- .uninstall

## God Nodes (most connected - your core abstractions)
1. `LifecycleCommand` - 14 edges
2. `HscaffoldCommand` - 12 edges
3. `RuleCommand` - 10 edges
4. `DoctorCommand` - 7 edges
5. `InitCommand` - 7 edges
6. `InterviewCommand` - 7 edges
7. `UninstallCommand` - 7 edges
8. `UpgradeCommand` - 7 edges
9. `Command class of ``hscaffold doctor``, which holds no logic and calls the…` - 1 edges
10. `Create the command. Args: version (Optional[PackageVersion]): Reader of the…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `InitCommand`  [INFERRED]
  hscaffold.py → init/init.py
- `HscaffoldCommand` --uses--> `InterviewCommand`  [INFERRED]
  hscaffold.py → interviews/interview.py
- `HscaffoldCommand` --uses--> `RuleCommand`  [INFERRED]
  hscaffold.py → rules/rule.py
- `InitCommand` --inherits--> `LifecycleCommand`  [EXTRACTED]
  init/init.py → lifecycle.py
- `InterviewCommand` --inherits--> `LifecycleCommand`  [EXTRACTED]
  interviews/interview.py → lifecycle.py

## Import Cycles
- None detected.

## Communities (14 total, 14 thin omitted)

## Knowledge Gaps
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HscaffoldCommand` connect `HscaffoldCommand` to `.enforce`, `.interview`, `.upgrade`, `.init`, `.doctor`, `.uninstall`, `hscaffold.py`?**
  _High betweenness centrality (0.418) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `HscaffoldCommand` (e.g. with `DoctorCommand` and `InitCommand`) actually correct?**
  _`HscaffoldCommand` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `.enforce` be split into smaller, more focused modules?**
  _Cohesion score 0.07661290322580645 - nodes in this community are weakly interconnected._
- **Why does `LifecycleCommand` connect `LifecycleCommand` to `.enforce`, `.interview`, `.upgrade`, `.init`, `.doctor`, `.uninstall`?**
  _High betweenness centrality (0.345) - this node is a cross-community bridge._
- **Should `LifecycleCommand` be split into smaller, more focused modules?**
  _Cohesion score 0.10952380952380952 - nodes in this community are weakly interconnected._
- **Why does `RuleCommand` connect `.enforce` to `doctor.py`, `LifecycleCommand`, `HscaffoldCommand`?**
  _High betweenness centrality (0.285) - this node is a cross-community bridge._
- **Should `.interview` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._