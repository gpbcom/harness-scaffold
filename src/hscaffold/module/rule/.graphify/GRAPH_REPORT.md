# Graph Report - rule

## Corpus Check
- 47 files · ~16,632 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 605 nodes · 959 edges · 41 communities (2 shown, 39 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 24 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- CheckTouchedHook
- RulePageFile
- .renderings
- RuleCheck
- RuleReportScreen
- rule_errors.py
- CommandOutputReader
- RuleIndexFile
- Hook
- HookEventReader
- RuleProof
- EnforcementRegistryFile
- EnforcerCommandRun
- FormatEditedHook
- .__init__
- EnforcerJudge
- HookSetFile
- RulesFlow
- .review
- FixRound

## God Nodes (most connected - your core abstractions)
1. `RuleIndexFile` - 19 edges
2. `SERuleError` - 16 edges
3. `RuleCheck` - 15 edges
4. `CommandOutputReader` - 13 edges
5. `EnforcerJudge` - 13 edges
6. `EnforcementRegistryFile` - 13 edges
7. `CheckTouchedHook` - 13 edges
8. `RulePageFile` - 13 edges
9. `RuleReportScreen` - 11 edges
10. `RuleProof` - 11 edges

## Surprising Connections (you probably didn't know these)
- `RuleCheck` --uses--> `EnforcementRegistryFile`  [INFERRED]
  check/check.py → enforcer/registry/file.py
- `RuleCheck` --uses--> `RuleIndexFile`  [INFERRED]
  check/check.py → index/index.py
- `RuleCheck` --uses--> `RulePageFile`  [INFERRED]
  check/check.py → index/page/page.py
- `RuleEnforcement` --uses--> `RuleCheck`  [INFERRED]
  enforcer/registry/registry.py → check/check.py
- `RuleCheckFlow` --uses--> `RuleProof`  [INFERRED]
  check/flow.py → enforcer/proof.py

## Import Cycles
- None detected.

## Communities (41 total, 39 thin omitted)

### Community 7 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleDefinitionUnreadableError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleEnforcerRunError, SERuleError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

### Community 11 - "HookEventReader"
Cohesion: 0.10
Nodes (5): HookEventReader, SEHookError, SEHookEventUnreadableError, SEHookSetUnreadableError, SEHookUnknownError

## Knowledge Gaps
- **39 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RuleIndexFile` connect `RuleIndexFile` to `typing`, `RulePageFile`, `.renderings`, `RuleCheck`, `RuleReportScreen`, `.__init__`?**
  _High betweenness centrality (0.125) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `RuleIndexFile` (e.g. with `RuleCheck` and `RuleEnforcement`) actually correct?**
  _`RuleIndexFile` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.06773211567732115 - nodes in this community are weakly interconnected._
- **Why does `RuleCheck` connect `RuleCheck` to `typing`, `RulePageFile`, `RuleReportScreen`, `RuleIndexFile`, `EnforcementRegistryFile`, `.__init__`?**
  _High betweenness centrality (0.103) - this node is a cross-community bridge._
- **Should `CheckTouchedHook` be split into smaller, more focused modules?**
  _Cohesion score 0.08021390374331551 - nodes in this community are weakly interconnected._
- **Why does `RuleProof` connect `RuleProof` to `typing`, `EnforcerJudge`, `RuleCheck`?**
  _High betweenness centrality (0.085) - this node is a cross-community bridge._
- **Should `RulePageFile` be split into smaller, more focused modules?**
  _Cohesion score 0.07130124777183601 - nodes in this community are weakly interconnected._