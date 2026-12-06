# Graph Report - commands

## Corpus Check
- 6 files · ~1,765 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 117 nodes · 139 edges · 9 communities (0 shown, 9 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- hscaffold.py
- LifecycleCommand
- .upgrade
- .uninstall
- DoctorCommand

## God Nodes (most connected - your core abstractions)
1. `LifecycleCommand` - 11 edges
2. `HscaffoldCommand` - 9 edges
3. `DoctorCommand` - 7 edges
4. `UninstallCommand` - 7 edges
5. `UpgradeCommand` - 7 edges
6. `Command class of ``hscaffold doctor``, which holds no logic and calls the…` - 1 edges
7. `Create the command. Args: version (Optional[PackageVersion]): Reader of the…` - 1 edges
8. `Give the method Typer runs for ``hscaffold doctor``. Returns: Callable[...,…` - 1 edges
9. `Diagnose the installation of one or both scopes. Args: ctx (typer.Context):…` - 1 edges
10. `Root command class of ``hscaffold``, with its Typer application and the…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `DoctorCommand`  [INFERRED]
  hscaffold.py → doctor.py
- `HscaffoldCommand` --uses--> `UninstallCommand`  [INFERRED]
  hscaffold.py → uninstall.py
- `HscaffoldCommand` --uses--> `UpgradeCommand`  [INFERRED]
  hscaffold.py → upgrade.py
- `DoctorCommand` --inherits--> `LifecycleCommand`  [EXTRACTED]
  doctor.py → lifecycle.py
- `UninstallCommand` --inherits--> `LifecycleCommand`  [EXTRACTED]
  uninstall.py → lifecycle.py

## Import Cycles
- None detected.

## Communities (9 total, 9 thin omitted)

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HscaffoldCommand` connect `hscaffold.py` to `.upgrade`, `.uninstall`, `DoctorCommand`, `._root`?**
  _High betweenness centrality (0.438) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `HscaffoldCommand` (e.g. with `DoctorCommand` and `UninstallCommand`) actually correct?**
  _`HscaffoldCommand` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `hscaffold.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09956709956709957 - nodes in this community are weakly interconnected._
- **Why does `LifecycleCommand` connect `LifecycleCommand` to `.upgrade`, `doctor.py`, `.uninstall`, `DoctorCommand`?**
  _High betweenness centrality (0.366) - this node is a cross-community bridge._
- **Should `LifecycleCommand` be split into smaller, more focused modules?**
  _Cohesion score 0.11764705882352941 - nodes in this community are weakly interconnected._
- **Why does `UpgradeCommand` connect `.upgrade` to `hscaffold.py`, `LifecycleCommand`, `doctor.py`?**
  _High betweenness centrality (0.309) - this node is a cross-community bridge._
- **Should `.upgrade` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._