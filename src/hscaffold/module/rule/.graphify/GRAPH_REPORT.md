# Graph Report - rule

## Corpus Check
- 34 files · ~15,185 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 519 nodes · 841 edges · 31 communities (2 shown, 29 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 15 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- RuleEnforcer
- RuleIndexFile
- HookFlow
- CheckTouchedHook
- RuleCheck
- rule_errors.py
- EnforcementRegistryFile
- RulePageFile
- RuleEnforcement
- HookSetFile
- RuleRender
- EnforcerCommandRun
- FormatEditedHook
- .review

## God Nodes (most connected - your core abstractions)
1. `RuleEnforcer` - 25 edges
2. `RuleIndexFile` - 21 edges
3. `RuleCheck` - 20 edges
4. `SERuleError` - 16 edges
5. `CheckTouchedHook` - 16 edges
6. `RulePageFile` - 16 edges
7. `EnforcementRegistryFile` - 13 edges
8. `HookFlow` - 11 edges
9. `FormatEditedHook` - 11 edges
10. `RuleRender` - 11 edges

## Surprising Connections (you probably didn't know these)
- `RuleCheck` --uses--> `RuleEnforcer`  [INFERRED]
  check/check.py → enforcer/enforcer.py
- `RuleCheck` --uses--> `EnforcementRegistryFile`  [INFERRED]
  check/check.py → enforcer/registry/file.py
- `RuleCheck` --uses--> `RuleIndexFile`  [INFERRED]
  check/check.py → index/index.py
- `RuleCheck` --uses--> `RulePageFile`  [INFERRED]
  check/check.py → index/page/page.py
- `RuleEnforcement` --uses--> `RuleCheck`  [INFERRED]
  enforcer/registry/registry.py → check/check.py

## Import Cycles
- None detected.

## Communities (31 total, 29 thin omitted)

### Community 6 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleDefinitionUnreadableError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleEnforcerRunError, SERuleError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 10 - "HookSetFile"
Cohesion: 0.10
Nodes (5): SEHookError, SEHookEventUnreadableError, SEHookSetUnreadableError, SEHookUnknownError, HookSetFile

## Knowledge Gaps
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RuleEnforcer` connect `RuleEnforcer` to `enforcer.py`, `EnforcerCommandRun`, `RuleCheck`, `EnforcementRegistryFile`?**
  _High betweenness centrality (0.211) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `RuleEnforcer` (e.g. with `RuleCheck` and `EnforcerCommandRunFactory`) actually correct?**
  _`RuleEnforcer` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `enforcer.py` be split into smaller, more focused modules?**
  _Cohesion score 0.052604698672114404 - nodes in this community are weakly interconnected._
- **Why does `RuleCheck` connect `RuleCheck` to `enforcer.py`, `RuleEnforcer`, `RuleIndexFile`, `EnforcementRegistryFile`, `RulePageFile`, `RuleEnforcement`?**
  _High betweenness centrality (0.177) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `RuleIndexFile` (e.g. with `RuleCheck` and `RuleEnforcement`) actually correct?**
  _`RuleIndexFile` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `RuleEnforcer` be split into smaller, more focused modules?**
  _Cohesion score 0.06599326599326599 - nodes in this community are weakly interconnected._
- **Why does `RuleIndexFile` connect `RuleIndexFile` to `enforcer.py`, `RuleCheck`, `EnforcementRegistryFile`, `RulePageFile`, `RuleEnforcement`, `RuleRender`?**
  _High betweenness centrality (0.164) - this node is a cross-community bridge._