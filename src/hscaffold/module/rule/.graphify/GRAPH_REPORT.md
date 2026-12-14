# Graph Report - rule

## Corpus Check
- 48 files · ~17,557 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 625 nodes · 999 edges · 39 communities (3 shown, 36 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 26 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- touched.py
- RuleLayout
- RuleText
- rule_errors.py
- CheckTouchedHook
- RulePageFile
- RuleCheck
- RuleReportScreen
- hook_errors.py
- CommandOutputReader
- RuleProof
- RuleIndexFile
- EnforcerCommandRun
- FormatEditedHook
- EnforcementRegistryFile
- EnforcerJudge
- HookSetFile
- RulesFlow
- .review
- FixRound

## God Nodes (most connected - your core abstractions)
1. `RuleText` - 19 edges
2. `SERuleError` - 18 edges
3. `RuleIndexFile` - 16 edges
4. `RuleCheck` - 15 edges
5. `EnforcerJudge` - 14 edges
6. `RulePageFile` - 14 edges
7. `CommandOutputReader` - 13 edges
8. `CheckTouchedHook` - 13 edges
9. `RuleLayout` - 13 edges
10. `EnforcementRegistryFile` - 12 edges

## Surprising Connections (you probably didn't know these)
- `RuleCheck` --uses--> `RuleDefinitionFile`  [INFERRED]
  check/check.py → definition/file.py
- `RuleCheck` --uses--> `RulePageFile`  [INFERRED]
  check/check.py → index/page_file.py
- `RuleCheck` --uses--> `RuleText`  [INFERRED]
  check/check.py → text.py
- `RuleEnforcement` --uses--> `RuleCheck`  [INFERRED]
  registry/enforcement.py → check/check.py
- `RuleCheckFlow` --uses--> `RuleProof`  [INFERRED]
  check/flow.py → enforcer/proof.py

## Import Cycles
- None detected.

## Communities (39 total, 36 thin omitted)

### Community 2 - "RuleLayout"
Cohesion: 0.06
Nodes (3): RuleLayout, RuleRender, RuleSource

### Community 4 - "rule_errors.py"
Cohesion: 0.09
Nodes (16): SERuleConfigRefusedError, SERuleDefinitionUnreadableError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleEnforcerRunError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError (+8 more)

### Community 9 - "hook_errors.py"
Cohesion: 0.10
Nodes (5): SEHookError, SEHookEventUnreadableError, SEHookSetUnreadableError, SEHookUnknownError, HookEventReader

## Knowledge Gaps
- **36 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RuleText` connect `RuleText` to `typing`, `RulePageFile`, `RuleCheck`, `RuleIndexFile`, `EnforcementRegistryFile`, `EnforcerJudge`?**
  _High betweenness centrality (0.120) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `RuleText` (e.g. with `RuleCheck` and `RuleDefinitionFile`) actually correct?**
  _`RuleText` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.06329113924050633 - nodes in this community are weakly interconnected._
- **Why does `EnforcerJudge` connect `EnforcerJudge` to `typing`, `RuleText`, `CommandOutputReader`, `RuleProof`, `EnforcerCommandRun`?**
  _High betweenness centrality (0.102) - this node is a cross-community bridge._
- **Should `touched.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05429864253393665 - nodes in this community are weakly interconnected._
- **Why does `RuleIndexFile` connect `RuleIndexFile` to `typing`, `RuleLayout`, `RuleText`, `RulePageFile`, `RuleReportScreen`?**
  _High betweenness centrality (0.094) - this node is a cross-community bridge._
- **Should `RuleLayout` be split into smaller, more focused modules?**
  _Cohesion score 0.06342494714587738 - nodes in this community are weakly interconnected._