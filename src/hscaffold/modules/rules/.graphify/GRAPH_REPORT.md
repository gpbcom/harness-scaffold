# Graph Report - rules

## Corpus Check
- 18 files · ~7,270 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 260 nodes · 415 edges · 17 communities (1 shown, 16 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 14 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- rule_errors.py
- RulesFlow
- RuleReportScreen
- RuleText
- RuleIndexFile
- EnforcementRegistryFile
- RuleCheck
- RulePageFile
- RuleCreation
- .review

## God Nodes (most connected - your core abstractions)
1. `RuleIndexFile` - 18 edges
2. `SERuleError` - 16 edges
3. `RuleText` - 15 edges
4. `RuleCheck` - 14 edges
5. `RulePageFile` - 14 edges
6. `EnforcementRegistryFile` - 12 edges
7. `RuleReportScreen` - 11 edges
8. `RuleCreation` - 10 edges
9. `RulesFlow` - 9 edges
10. `RuleEnforcement` - 9 edges

## Surprising Connections (you probably didn't know these)
- `RuleCheck` --uses--> `RuleIndexFile`  [INFERRED]
  checks/check.py → indexes/file.py
- `RuleCheck` --uses--> `RulePageFile`  [INFERRED]
  checks/check.py → indexes/page_file.py
- `RuleCheck` --uses--> `RuleText`  [INFERRED]
  checks/check.py → text.py
- `RuleEnforcement` --uses--> `RuleCheck`  [INFERRED]
  registries/enforcement.py → checks/check.py
- `RuleEnforcement` --uses--> `RuleReportScreen`  [INFERRED]
  registries/enforcement.py → checks/report_screen.py

## Import Cycles
- None detected.

## Communities (17 total, 16 thin omitted)

### Community 1 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

## Knowledge Gaps
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RuleIndexFile` connect `RuleIndexFile` to `checks/check.py`, `RulesFlow`, `RuleText`, `RuleCheck`, `RuleCreation`?**
  _High betweenness centrality (0.207) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `RuleIndexFile` (e.g. with `RuleCheck` and `RuleCreation`) actually correct?**
  _`RuleIndexFile` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `checks/check.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11295681063122924 - nodes in this community are weakly interconnected._
- **Why does `RuleCheck` connect `RuleCheck` to `checks/check.py`, `RulesFlow`, `RuleReportScreen`, `RuleText`, `RuleIndexFile`, `RulePageFile`?**
  _High betweenness centrality (0.191) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `RuleText` (e.g. with `RuleCheck` and `RuleCreation`) actually correct?**
  _`RuleText` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `rule_errors.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09655172413793103 - nodes in this community are weakly interconnected._
- **Why does `RuleText` connect `RuleText` to `checks/check.py`, `RuleIndexFile`, `EnforcementRegistryFile`, `RuleCheck`, `RulePageFile`, `RuleCreation`?**
  _High betweenness centrality (0.151) - this node is a cross-community bridge._