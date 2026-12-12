# Graph Report - rules

## Corpus Check
- 18 files · ~7,270 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 260 nodes · 417 edges · 18 communities (1 shown, 17 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 16 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- rule_errors.py
- RuleReportScreen
- RuleText
- RuleIndexFile
- EnforcementRegistryFile
- RuleCheck
- RulePageFile
- RulesFlow
- RuleCreation
- RuleEnforcement
- .review

## God Nodes (most connected - your core abstractions)
1. `RuleIndexFile` - 18 edges
2. `SERuleError` - 16 edges
3. `RuleCheck` - 15 edges
4. `RuleText` - 15 edges
5. `RulePageFile` - 14 edges
6. `EnforcementRegistryFile` - 14 edges
7. `RuleReportScreen` - 11 edges
8. `RuleCreation` - 10 edges
9. `RuleEnforcement` - 10 edges
10. `RulesFlow` - 9 edges

## Surprising Connections (you probably didn't know these)
- `RuleCheck` --uses--> `RuleIndexFile`  [INFERRED]
  checks/check.py → indexes/index_file.py
- `RuleCheck` --uses--> `RulePageFile`  [INFERRED]
  checks/check.py → indexes/index_page_file.py
- `RuleCheck` --uses--> `EnforcementRegistryFile`  [INFERRED]
  checks/check.py → registries/registry_file.py
- `RuleCheck` --uses--> `RuleText`  [INFERRED]
  checks/check.py → rule_text.py
- `RuleEnforcement` --uses--> `RuleCheck`  [INFERRED]
  registries/registry_enforcement.py → checks/check.py

## Import Cycles
- None detected.

## Communities (18 total, 17 thin omitted)

### Community 1 - "rule_errors.py"
Cohesion: 0.10
Nodes (14): SERuleConfigRefusedError, SERuleEnforcerKindUnknownError, SERuleEnforcerPathMissingError, SERuleError, SERuleFileUnreadableError, SERuleFileUnwritableError, SERuleIndexMalformedError, SERuleInputMissingError (+6 more)

## Knowledge Gaps
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RuleIndexFile` connect `RuleIndexFile` to `check.py`, `RuleText`, `RuleCheck`, `RuleCreation`, `RuleEnforcement`?**
  _High betweenness centrality (0.205) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `RuleIndexFile` (e.g. with `RuleCheck` and `RuleCreation`) actually correct?**
  _`RuleIndexFile` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `check.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11295681063122924 - nodes in this community are weakly interconnected._
- **Why does `RuleCheck` connect `RuleCheck` to `check.py`, `RuleReportScreen`, `RuleText`, `RuleIndexFile`, `EnforcementRegistryFile`, `RulePageFile`, `RuleEnforcement`?**
  _High betweenness centrality (0.201) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `RuleCheck` (e.g. with `RuleCheckFlow` and `RuleIndexFile`) actually correct?**
  _`RuleCheck` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `rule_errors.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09655172413793103 - nodes in this community are weakly interconnected._
- **Why does `EnforcementRegistryFile` connect `EnforcementRegistryFile` to `check.py`, `RuleEnforcement`, `RuleText`, `RuleCheck`?**
  _High betweenness centrality (0.153) - this node is a cross-community bridge._