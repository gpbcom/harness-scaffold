# Graph Report - rule

## Corpus Check
- 24 files · ~8,972 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 314 nodes · 496 edges · 22 communities (1 shown, 21 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 17 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- RuleLayout
- RuleReportScreen
- rule_errors.py
- RuleCheck
- RuleIndexFile
- RuleText
- RulePageFile
- EnforcementRegistryFile
- RulesFlow
- RuleCreation
- RuleSource
- .review

## God Nodes (most connected - your core abstractions)
1. `RuleIndexFile` - 20 edges
2. `SERuleError` - 16 edges
3. `RuleText` - 15 edges
4. `RuleCheck` - 14 edges
5. `RulePageFile` - 14 edges
6. `RuleLayout` - 13 edges
7. `EnforcementRegistryFile` - 12 edges
8. `RuleReportScreen` - 11 edges
9. `RuleCreation` - 10 edges
10. `RulesFlow` - 9 edges

## Surprising Connections (you probably didn't know these)
- `RuleCheck` --uses--> `RuleIndexFile`  [INFERRED]
  check/check.py → index/file.py
- `RuleCheck` --uses--> `RulePageFile`  [INFERRED]
  check/check.py → index/page_file.py
- `RuleCheck` --uses--> `RuleText`  [INFERRED]
  check/check.py → text.py
- `RuleEnforcement` --uses--> `RuleCheck`  [INFERRED]
  registry/enforcement.py → check/check.py
- `RuleCreation` --uses--> `RuleText`  [INFERRED]
  index/creation.py → text.py

## Import Cycles
- None detected.

## Communities (22 total, 21 thin omitted)

### Community 3 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

## Knowledge Gaps
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RuleIndexFile` connect `RuleIndexFile` to `check/check.py`, `RuleReportScreen`, `RuleCheck`, `RuleText`, `RulePageFile`, `RuleCreation`, `RuleSource`?**
  _High betweenness centrality (0.262) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `RuleIndexFile` (e.g. with `RuleCheck` and `RuleCreation`) actually correct?**
  _`RuleIndexFile` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `check/check.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09551020408163265 - nodes in this community are weakly interconnected._
- **Why does `RuleCheck` connect `RuleCheck` to `check/check.py`, `RuleReportScreen`, `RuleIndexFile`, `RuleText`, `RulePageFile`?**
  _High betweenness centrality (0.155) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `RuleText` (e.g. with `RuleCheck` and `RuleCreation`) actually correct?**
  _`RuleText` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `RuleLayout` be split into smaller, more focused modules?**
  _Cohesion score 0.09195402298850575 - nodes in this community are weakly interconnected._
- **Why does `RuleSource` connect `RuleSource` to `check/check.py`, `RuleLayout`, `RuleIndexFile`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._