# Graph Report - rule

## Corpus Check
- 38 files · ~13,389 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 488 nodes · 763 edges · 30 communities (2 shown, 28 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 21 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- rule_errors.py
- RuleLayout
- RuleText
- touched.py
- CheckTouchedHook
- RuleReportScreen
- RulesFlow
- HookFlow
- RuleIndexFile
- RuleCheck
- FormatEditedHook
- EnforcementRegistryFile
- HookSetFile
- .review
- FixRound

## God Nodes (most connected - your core abstractions)
1. `SERuleError` - 16 edges
2. `RuleIndexFile` - 16 edges
3. `RuleText` - 15 edges
4. `CheckTouchedHook` - 14 edges
5. `RulePageFile` - 14 edges
6. `RuleCheck` - 13 edges
7. `RuleLayout` - 13 edges
8. `EnforcementRegistryFile` - 12 edges
9. `RuleReportScreen` - 11 edges
10. `FormatEditedHook` - 11 edges

## Surprising Connections (you probably didn't know these)
- `RuleCheck` --uses--> `RulePageFile`  [INFERRED]
  check/check.py → index/page_file.py
- `RuleCheck` --uses--> `RuleText`  [INFERRED]
  check/check.py → text.py
- `RuleEnforcement` --uses--> `RuleCheck`  [INFERRED]
  registry/enforcement.py → check/check.py
- `RuleCreation` --uses--> `RuleText`  [INFERRED]
  index/creation.py → text.py
- `RuleIndexFile` --uses--> `RuleText`  [INFERRED]
  index/file.py → text.py

## Import Cycles
- None detected.

## Communities (30 total, 28 thin omitted)

### Community 1 - "rule_errors.py"
Cohesion: 0.07
Nodes (18): SEHookError, SEHookEventUnreadableError, SEHookSetUnreadableError, SEHookUnknownError, SERuleConfigRefusedError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleError (+10 more)

### Community 2 - "RuleLayout"
Cohesion: 0.07
Nodes (3): RuleLayout, RuleRender, RuleSource

## Knowledge Gaps
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RuleIndexFile` connect `RuleIndexFile` to `typing`, `RuleText`, `RuleReportScreen`, `RulesFlow`?**
  _High betweenness centrality (0.120) - this node is a cross-community bridge._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.08007013442431327 - nodes in this community are weakly interconnected._
- **Why does `CheckTouchedHook` connect `CheckTouchedHook` to `HookFlow`, `touched.py`, `HookSetFile`, `FixRound`?**
  _High betweenness centrality (0.107) - this node is a cross-community bridge._
- **Should `rule_errors.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06736353077816493 - nodes in this community are weakly interconnected._
- **Why does `RuleCheck` connect `RuleCheck` to `typing`, `RuleText`, `RuleReportScreen`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Should `RuleLayout` be split into smaller, more focused modules?**
  _Cohesion score 0.07179487179487179 - nodes in this community are weakly interconnected._
- **Should `RuleText` be split into smaller, more focused modules?**
  _Cohesion score 0.06025641025641026 - nodes in this community are weakly interconnected._