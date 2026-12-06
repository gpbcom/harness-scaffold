# Graph Report - commands

## Corpus Check
- 6 files · ~1,560 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 95 nodes · 120 edges · 9 communities (0 shown, 9 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- .uninstall
- .doctor
- HscaffoldCommand
- PackageVersion

## God Nodes (most connected - your core abstractions)
1. `HscaffoldCommand` - 10 edges
2. `PackageVersion` - 10 edges
3. `DoctorCommand` - 6 edges
4. `UpgradeCommand` - 6 edges
5. `UninstallCommand` - 5 edges
6. `Command class of ``hscaffold doctor``, which holds no logic and calls the…` - 1 edges
7. `Create the command. Args: version (Optional[PackageVersion]): Reader of the…` - 1 edges
8. `Diagnose the installation of one or both scopes. Args: ctx (typer.Context):…` - 1 edges
9. `Root command class of ``hscaffold``, with its Typer application and the…` - 1 edges
10. `Create the command. Args: version (Optional[PackageVersion]): Reader of the…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `DoctorCommand` --uses--> `PackageVersion`  [INFERRED]
  doctor_command.py → package_version.py
- `HscaffoldCommand` --uses--> `DoctorCommand`  [INFERRED]
  hscaffold_command.py → doctor_command.py
- `HscaffoldCommand` --uses--> `PackageVersion`  [INFERRED]
  hscaffold_command.py → package_version.py
- `HscaffoldCommand` --uses--> `UninstallCommand`  [INFERRED]
  hscaffold_command.py → uninstall_command.py
- `HscaffoldCommand` --uses--> `UpgradeCommand`  [INFERRED]
  hscaffold_command.py → upgrade_command.py

## Import Cycles
- None detected.

## Communities (9 total, 9 thin omitted)

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HscaffoldCommand` connect `HscaffoldCommand` to `.uninstall`, `.doctor`, `PackageVersion`, `hscaffold_command.py`, `.__init__`?**
  _High betweenness centrality (0.528) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `HscaffoldCommand` (e.g. with `DoctorCommand` and `PackageVersion`) actually correct?**
  _`HscaffoldCommand` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `.uninstall` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
- **Why does `UninstallCommand` connect `.uninstall` to `doctor_command.py`, `HscaffoldCommand`?**
  _High betweenness centrality (0.275) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `PackageVersion` (e.g. with `DoctorCommand` and `HscaffoldCommand`) actually correct?**
  _`PackageVersion` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.doctor` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `PackageVersion` connect `PackageVersion` to `doctor_command.py`, `.doctor`, `HscaffoldCommand`, `.__init__`?**
  _High betweenness centrality (0.244) - this node is a cross-community bridge._