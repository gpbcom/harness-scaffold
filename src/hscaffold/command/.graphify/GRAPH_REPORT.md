# Graph Report - command

## Corpus Check
- 23 files · ~5,755 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 342 nodes · 437 edges · 24 communities (0 shown, 24 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 13 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- hscaffold.py
- .enforce
- LifecycleCommand
- TicketCommand
- .interview
- CredentialsCommand
- .new
- .hook
- .upgrade
- .init
- .doctor
- .uninstall
- .init
- spec.py
- SpecCheckCommand

## God Nodes (most connected - your core abstractions)
1. `LifecycleCommand` - 19 edges
2. `HscaffoldCommand` - 16 edges
3. `RuleCommand` - 10 edges
4. `TicketCommand` - 10 edges
5. `CredentialsCommand` - 8 edges
6. `DoctorCommand` - 7 edges
7. `HookCommand` - 7 edges
8. `InitCommand` - 7 edges
9. `InterviewCommand` - 7 edges
10. `SpecCheckCommand` - 7 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `CredentialsCommand`  [INFERRED]
  hscaffold.py → credential/credentials.py
- `HscaffoldCommand` --uses--> `HookCommand`  [INFERRED]
  hscaffold.py → hook/hook.py
- `HscaffoldCommand` --uses--> `InitCommand`  [INFERRED]
  hscaffold.py → init/init.py
- `HscaffoldCommand` --uses--> `InterviewCommand`  [INFERRED]
  hscaffold.py → interview/interview.py
- `HscaffoldCommand` --uses--> `RuleCommand`  [INFERRED]
  hscaffold.py → rule/rule.py

## Import Cycles
- None detected.

## Communities (24 total, 24 thin omitted)

## Knowledge Gaps
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HscaffoldCommand` connect `hscaffold.py` to `.enforce`, `TicketCommand`, `.interview`, `CredentialsCommand`, `.hook`, `.upgrade`, `.init`, `.doctor`, `.uninstall`, `spec.py`?**
  _High betweenness centrality (0.369) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `HscaffoldCommand` (e.g. with `CredentialsCommand` and `DoctorCommand`) actually correct?**
  _`HscaffoldCommand` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.10661268556005399 - nodes in this community are weakly interconnected._
- **Why does `LifecycleCommand` connect `LifecycleCommand` to `.enforce`, `TicketCommand`, `.interview`, `.new`, `.hook`, `.upgrade`, `.init`, `.doctor`, `.uninstall`, `.init`, `SpecCheckCommand`?**
  _High betweenness centrality (0.365) - this node is a cross-community bridge._
- **Should `hscaffold.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05873015873015873 - nodes in this community are weakly interconnected._
- **Why does `RuleCommand` connect `.enforce` to `logging`, `hscaffold.py`, `LifecycleCommand`?**
  _High betweenness centrality (0.173) - this node is a cross-community bridge._
- **Should `.enforce` be split into smaller, more focused modules?**
  _Cohesion score 0.07661290322580645 - nodes in this community are weakly interconnected._