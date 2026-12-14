# Graph Report - command

## Corpus Check
- 20 files · ~5,055 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 299 nodes · 373 edges · 22 communities (0 shown, 22 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 11 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- .enforce
- LifecycleCommand
- .interview
- CredentialsCommand
- HscaffoldCommand
- .new
- .hook
- .upgrade
- .init
- .doctor
- .uninstall
- .init
- SpecCommand

## God Nodes (most connected - your core abstractions)
1. `LifecycleCommand` - 17 edges
2. `HscaffoldCommand` - 15 edges
3. `RuleCommand` - 10 edges
4. `CredentialsCommand` - 8 edges
5. `DoctorCommand` - 7 edges
6. `HookCommand` - 7 edges
7. `InitCommand` - 7 edges
8. `InterviewCommand` - 7 edges
9. `SpecNewCommand` - 7 edges
10. `UninstallCommand` - 7 edges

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

## Communities (22 total, 22 thin omitted)

## Knowledge Gaps
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HscaffoldCommand` connect `HscaffoldCommand` to `.enforce`, `.interview`, `CredentialsCommand`, `.hook`, `.upgrade`, `.init`, `.doctor`, `.uninstall`, `hscaffold.py`, `SpecCommand`?**
  _High betweenness centrality (0.396) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `HscaffoldCommand` (e.g. with `CredentialsCommand` and `DoctorCommand`) actually correct?**
  _`HscaffoldCommand` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `.enforce` be split into smaller, more focused modules?**
  _Cohesion score 0.06825396825396825 - nodes in this community are weakly interconnected._
- **Why does `LifecycleCommand` connect `LifecycleCommand` to `.enforce`, `.interview`, `.new`, `.hook`, `.upgrade`, `.init`, `.doctor`, `.uninstall`, `.init`?**
  _High betweenness centrality (0.350) - this node is a cross-community bridge._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.1310483870967742 - nodes in this community are weakly interconnected._
- **Why does `RuleCommand` connect `.enforce` to `LifecycleCommand`, `HscaffoldCommand`?**
  _High betweenness centrality (0.197) - this node is a cross-community bridge._
- **Should `LifecycleCommand` be split into smaller, more focused modules?**
  _Cohesion score 0.10952380952380952 - nodes in this community are weakly interconnected._