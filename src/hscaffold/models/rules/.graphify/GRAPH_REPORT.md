# Graph Report - rules

## Corpus Check
- 30 files · ~4,942 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 258 nodes · 344 edges · 29 communities (6 shown, 23 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 8 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- EnforcementRegistry
- RuleEntry
- hscaffold_exceptions
- RuleReport
- RuleFinding
- RulePage
- SEInvalidRuleReportException
- SEInvalidRuleFindingException
- SEInvalidRulePageException
- GapChange
- EnforcerKind
- SEInvalidGapChangeException
- SEInvalidEnforcerException

## God Nodes (most connected - your core abstractions)
1. `RuleEntry` - 16 edges
2. `RuleReport` - 14 edges
3. `RuleFinding` - 12 edges
4. `EnforcementRegistry` - 12 edges
5. `Enforcer` - 11 edges
6. `RulePage` - 9 edges
7. `SEInvalidRuleReportException` - 9 edges
8. `SEInvalidRuleEntryException` - 8 edges
9. `SEInvalidRuleFindingException` - 8 edges
10. `GapChange` - 8 edges

## Surprising Connections (you probably didn't know these)
- `Enforcer` --uses--> `EnforcerKind`  [INFERRED]
  enforcers/enforcer.py → enums.py
- `GapChange` --uses--> `RuleEntry`  [INFERRED]
  gaps/gap_change.py → entries/entry.py
- `EnforcementRegistry` --uses--> `RuleEntry`  [INFERRED]
  registries/registry.py → entries/entry.py
- `RuleReport` --uses--> `RuleEntry`  [INFERRED]
  reports/report.py → entries/entry.py
- `RuleFinding` --uses--> `FindingKind`  [INFERRED]
  findings/finding.py → enums.py

## Import Cycles
- None detected.

## Communities (29 total, 23 thin omitted)

### Community 3 - "hscaffold_exceptions"
Cohesion: 0.12
Nodes (8): SEInvalidRuleEntryException, SERuleEntryInvalidId, SERuleEntryInvalidLine, SERuleEntryInvalidRetired, SERuleEntryInvalidStatement, SERuleEntryInvalidTitle, SEEnforcementRegistryInvalidRules, SEInvalidEnforcementRegistryException

### Community 7 - "SEInvalidRuleReportException"
Cohesion: 0.17
Nodes (7): SEInvalidRuleReportException, SERuleReportInvalidEntries, SERuleReportInvalidFindings, SERuleReportInvalidPageCount, SERuleReportInvalidRegistry, SERuleReportInvalidRegistryPath, SERuleReportInvalidStatementLinesMax

### Community 8 - "SEInvalidRuleFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleFindingException, SERuleFindingInvalidFile, SERuleFindingInvalidKind, SERuleFindingInvalidLine, SERuleFindingInvalidRuleId, SERuleFindingInvalidSubject

### Community 9 - "SEInvalidRulePageException"
Cohesion: 0.20
Nodes (6): SEInvalidRulePageException, SERulePageInvalidCheck, SERulePageInvalidId, SERulePageInvalidRule, SERulePageInvalidTitle, SERulePageInvalidWhy

### Community 12 - "SEInvalidGapChangeException"
Cohesion: 0.23
Nodes (5): SEGapChangeInvalidFixPaths, SEGapChangeInvalidRuleIds, SEGapChangeInvalidTestPaths, SEGapChangeInvalidTestsPassingWithoutFix, SEInvalidGapChangeException

### Community 13 - "SEInvalidEnforcerException"
Cohesion: 0.27
Nodes (4): SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidWhat, SEInvalidEnforcerException

## Knowledge Gaps
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RuleReport` connect `RuleReport` to `EnforcementRegistry`, `RuleEntry`, `registry.py`, `RuleFinding`?**
  _High betweenness centrality (0.246) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `RuleEntry` (e.g. with `GapChange` and `EnforcementRegistry`) actually correct?**
  _`RuleEntry` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `EnforcementRegistry` be split into smaller, more focused modules?**
  _Cohesion score 0.10153846153846154 - nodes in this community are weakly interconnected._
- **Why does `EnforcementRegistry` connect `EnforcementRegistry` to `RuleEntry`, `registry.py`, `RuleReport`?**
  _High betweenness centrality (0.216) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `RuleReport` (e.g. with `RuleEntry` and `RuleFinding`) actually correct?**
  _`RuleReport` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `RuleEntry` be split into smaller, more focused modules?**
  _Cohesion score 0.11857707509881422 - nodes in this community are weakly interconnected._
- **Why does `RuleEntry` connect `RuleEntry` to `EnforcementRegistry`, `registry.py`, `GapChange`, `RuleReport`?**
  _High betweenness centrality (0.192) - this node is a cross-community bridge._