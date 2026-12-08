# Graph Report - commands

## Corpus Check
- 10 files · ~2,331 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 156 nodes · 191 edges · 13 communities (0 shown, 13 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- LifecycleCommand
- .upgrade
- .doctor
- .uninstall
- InterviewCommand
- .init
- HscaffoldCommand

## God Nodes (most connected - your core abstractions)
1. `LifecycleCommand` - 13 edges
2. `HscaffoldCommand` - 11 edges
3. `DoctorCommand` - 7 edges
4. `InitCommand` - 7 edges
5. `InterviewCommand` - 7 edges
6. `UninstallCommand` - 7 edges
7. `UpgradeCommand` - 7 edges
8. `Command class of ``hscaffold doctor``, which holds no logic and calls the…` - 1 edges
9. `Create the command. Args: version (Optional[PackageVersion]): Reader of the…` - 1 edges
10. `Give the method Typer runs for ``hscaffold doctor``. Returns: Callable[...,…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `InitCommand`  [INFERRED]
  hscaffold.py → init/init.py
- `HscaffoldCommand` --uses--> `InterviewCommand`  [INFERRED]
  hscaffold.py → interviews/interview.py
- `InitCommand` --inherits--> `LifecycleCommand`  [EXTRACTED]
  init/init.py → lifecycle.py
- `InterviewCommand` --inherits--> `LifecycleCommand`  [EXTRACTED]
  interviews/interview.py → lifecycle.py
- `HscaffoldCommand` --uses--> `DoctorCommand`  [INFERRED]
  hscaffold.py → doctor.py

## Import Cycles
- None detected.

## Communities (13 total, 13 thin omitted)

## Knowledge Gaps
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HscaffoldCommand` connect `HscaffoldCommand` to `.upgrade`, `.doctor`, `.uninstall`, `InterviewCommand`, `.init`, `hscaffold.py`, `._root`?**
  _High betweenness centrality (0.426) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `HscaffoldCommand` (e.g. with `DoctorCommand` and `InitCommand`) actually correct?**
  _`HscaffoldCommand` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `LifecycleCommand` be split into smaller, more focused modules?**
  _Cohesion score 0.10952380952380952 - nodes in this community are weakly interconnected._
- **Why does `LifecycleCommand` connect `LifecycleCommand` to `.upgrade`, `.doctor`, `.uninstall`, `InterviewCommand`, `.init`?**
  _High betweenness centrality (0.348) - this node is a cross-community bridge._
- **Should `.upgrade` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Why does `UpgradeCommand` connect `.upgrade` to `HscaffoldCommand`, `doctor.py`, `LifecycleCommand`?**
  _High betweenness centrality (0.220) - this node is a cross-community bridge._
- **Should `.doctor` be split into smaller, more focused modules?**
  _Cohesion score 0.11764705882352941 - nodes in this community are weakly interconnected._