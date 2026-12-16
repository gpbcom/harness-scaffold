# Graph Report - command

## Corpus Check
- 21 files · ~5,342 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 315 nodes · 395 edges · 22 communities (0 shown, 22 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 12 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- hscaffold.py
- .enforce
- LifecycleCommand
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
1. `LifecycleCommand` - 18 edges
2. `HscaffoldCommand` - 15 edges
3. `RuleCommand` - 10 edges
4. `CredentialsCommand` - 8 edges
5. `DoctorCommand` - 7 edges
6. `HookCommand` - 7 edges
7. `InitCommand` - 7 edges
8. `InterviewCommand` - 7 edges
9. `SpecCheckCommand` - 7 edges
10. `SpecNewCommand` - 7 edges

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

- **Why does `HscaffoldCommand` connect `hscaffold.py` to `.enforce`, `.interview`, `CredentialsCommand`, `.hook`, `.upgrade`, `.init`, `.doctor`, `.uninstall`, `spec.py`?**
  _High betweenness centrality (0.369) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `HscaffoldCommand` (e.g. with `CredentialsCommand` and `DoctorCommand`) actually correct?**
  _`HscaffoldCommand` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.12100840336134454 - nodes in this community are weakly interconnected._
- **Why does `LifecycleCommand` connect `LifecycleCommand` to `.enforce`, `.interview`, `.new`, `.hook`, `.upgrade`, `.init`, `.doctor`, `.uninstall`, `.init`, `SpecCheckCommand`?**
  _High betweenness centrality (0.367) - this node is a cross-community bridge._
- **Should `hscaffold.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06050420168067227 - nodes in this community are weakly interconnected._
- **Why does `RuleCommand` connect `.enforce` to `logging`, `hscaffold.py`, `LifecycleCommand`?**
  _High betweenness centrality (0.188) - this node is a cross-community bridge._
- **Should `.enforce` be split into smaller, more focused modules?**
  _Cohesion score 0.07661290322580645 - nodes in this community are weakly interconnected._