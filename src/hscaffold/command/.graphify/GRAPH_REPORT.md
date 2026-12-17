# Graph Report - command

## Corpus Check
- 19 files · ~5,330 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 306 nodes · 397 edges · 21 communities (0 shown, 21 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 11 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- .enforce
- hscaffold.py
- .new
- LifecycleCommand
- TicketCommand
- .interview
- CredentialsCommand
- .hook
- .upgrade
- .init
- .doctor
- .uninstall

## God Nodes (most connected - your core abstractions)
1. `LifecycleCommand` - 17 edges
2. `HscaffoldCommand` - 16 edges
3. `RuleCommand` - 10 edges
4. `SpecCommand` - 10 edges
5. `TicketCommand` - 10 edges
6. `CredentialsCommand` - 8 edges
7. `DoctorCommand` - 7 edges
8. `UninstallCommand` - 7 edges
9. `UpgradeCommand` - 7 edges
10. `HookCommand` - 7 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `CredentialsCommand`  [INFERRED]
  hscaffold.py → credential/credential.py
- `HscaffoldCommand` --uses--> `DoctorCommand`  [INFERRED]
  hscaffold.py → lifecycle/doctor.py
- `HscaffoldCommand` --uses--> `UninstallCommand`  [INFERRED]
  hscaffold.py → lifecycle/uninstall.py
- `HscaffoldCommand` --uses--> `UpgradeCommand`  [INFERRED]
  hscaffold.py → lifecycle/upgrade.py
- `HscaffoldCommand` --uses--> `HookCommand`  [INFERRED]
  hscaffold.py → rule/hook.py

## Import Cycles
- None detected.

## Communities (21 total, 21 thin omitted)

## Knowledge Gaps
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HscaffoldCommand` connect `hscaffold.py` to `.enforce`, `.new`, `TicketCommand`, `.interview`, `CredentialsCommand`, `.hook`, `.upgrade`, `.init`, `.doctor`, `.uninstall`, `._root`?**
  _High betweenness centrality (0.455) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `HscaffoldCommand` (e.g. with `CredentialsCommand` and `DoctorCommand`) actually correct?**
  _`HscaffoldCommand` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.10510510510510511 - nodes in this community are weakly interconnected._
- **Why does `LifecycleCommand` connect `LifecycleCommand` to `.enforce`, `.new`, `TicketCommand`, `.interview`, `.hook`, `.upgrade`, `.init`, `.doctor`, `.uninstall`?**
  _High betweenness centrality (0.299) - this node is a cross-community bridge._
- **Should `.enforce` be split into smaller, more focused modules?**
  _Cohesion score 0.07661290322580645 - nodes in this community are weakly interconnected._
- **Why does `RuleCommand` connect `.enforce` to `logging`, `hscaffold.py`, `LifecycleCommand`?**
  _High betweenness centrality (0.191) - this node is a cross-community bridge._
- **Should `hscaffold.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07671957671957672 - nodes in this community are weakly interconnected._