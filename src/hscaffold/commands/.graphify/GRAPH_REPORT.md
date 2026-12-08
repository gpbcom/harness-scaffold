# Graph Report - commands

## Corpus Check
- 8 files · ~2,071 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 137 nodes · 166 edges · 11 communities (0 shown, 11 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- hscaffold.py
- LifecycleCommand
- .doctor
- .uninstall
- InterviewCommand
- UpgradeCommand

## God Nodes (most connected - your core abstractions)
1. `LifecycleCommand` - 12 edges
2. `HscaffoldCommand` - 10 edges
3. `DoctorCommand` - 7 edges
4. `InterviewCommand` - 7 edges
5. `UninstallCommand` - 7 edges
6. `UpgradeCommand` - 7 edges
7. `Command class of ``hscaffold doctor``, which holds no logic and calls the…` - 1 edges
8. `Create the command. Args: version (Optional[PackageVersion]): Reader of the…` - 1 edges
9. `Give the method Typer runs for ``hscaffold doctor``. Returns: Callable[...,…` - 1 edges
10. `Diagnose the installation of one or both scopes. Args: ctx (typer.Context):…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `InterviewCommand`  [INFERRED]
  hscaffold.py → interviews/interview.py
- `InterviewCommand` --inherits--> `LifecycleCommand`  [EXTRACTED]
  interviews/interview.py → lifecycle.py
- `HscaffoldCommand` --uses--> `DoctorCommand`  [INFERRED]
  hscaffold.py → doctor.py
- `HscaffoldCommand` --uses--> `UninstallCommand`  [INFERRED]
  hscaffold.py → uninstall.py
- `HscaffoldCommand` --uses--> `UpgradeCommand`  [INFERRED]
  hscaffold.py → upgrade.py

## Import Cycles
- None detected.

## Communities (11 total, 11 thin omitted)

## Knowledge Gaps
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HscaffoldCommand` connect `hscaffold.py` to `.doctor`, `.uninstall`, `InterviewCommand`, `UpgradeCommand`, `._root`?**
  _High betweenness centrality (0.430) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `HscaffoldCommand` (e.g. with `DoctorCommand` and `InterviewCommand`) actually correct?**
  _`HscaffoldCommand` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `hscaffold.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09486166007905138 - nodes in this community are weakly interconnected._
- **Why does `LifecycleCommand` connect `LifecycleCommand` to `doctor.py`, `.doctor`, `.uninstall`, `InterviewCommand`, `UpgradeCommand`?**
  _High betweenness centrality (0.356) - this node is a cross-community bridge._
- **Should `LifecycleCommand` be split into smaller, more focused modules?**
  _Cohesion score 0.11764705882352941 - nodes in this community are weakly interconnected._
- **Why does `UpgradeCommand` connect `UpgradeCommand` to `hscaffold.py`, `doctor.py`, `LifecycleCommand`, `.upgrade`?**
  _High betweenness centrality (0.255) - this node is a cross-community bridge._
- **Should `.doctor` be split into smaller, more focused modules?**
  _Cohesion score 0.11764705882352941 - nodes in this community are weakly interconnected._