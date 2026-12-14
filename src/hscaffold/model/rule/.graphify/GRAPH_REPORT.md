# Graph Report - rule

## Corpus Check
- 34 files · ~5,664 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 292 nodes · 390 edges · 33 communities (7 shown, 26 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 8 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- EnforcementRegistry
- RuleEntry
- RuleReport
- hscaffold_exception
- RuleFinding
- RulePage
- SEInvalidRuleReportException
- RuleRendering
- SEInvalidRuleEntryException
- SEInvalidRuleFindingException
- SEInvalidRulePageException
- SEInvalidRuleRenderingException
- GapChange
- EnforcerKind
- SEInvalidGapChangeException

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
  enforcer/enforcer.py → enums.py
- `GapChange` --uses--> `RuleEntry`  [INFERRED]
  gap/change.py → entry/entry.py
- `EnforcementRegistry` --uses--> `RuleEntry`  [INFERRED]
  registry/registry.py → entry/entry.py
- `RuleReport` --uses--> `RuleEntry`  [INFERRED]
  report/report.py → entry/entry.py
- `RuleFinding` --uses--> `FindingKind`  [INFERRED]
  finding/finding.py → enums.py

## Import Cycles
- None detected.

## Communities (33 total, 26 thin omitted)

### Community 4 - "hscaffold_exception"
Cohesion: 0.15
Nodes (6): SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidWhat, SEInvalidEnforcerException, SEEnforcementRegistryInvalidRules, SEInvalidEnforcementRegistryException

### Community 7 - "SEInvalidRuleReportException"
Cohesion: 0.17
Nodes (7): SEInvalidRuleReportException, SERuleReportInvalidEntries, SERuleReportInvalidFindings, SERuleReportInvalidPageCount, SERuleReportInvalidRegistry, SERuleReportInvalidRegistryPath, SERuleReportInvalidStatementLinesMax

### Community 9 - "SEInvalidRuleEntryException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleEntryException, SERuleEntryInvalidId, SERuleEntryInvalidLine, SERuleEntryInvalidRetired, SERuleEntryInvalidStatement, SERuleEntryInvalidTitle

### Community 10 - "SEInvalidRuleFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleFindingException, SERuleFindingInvalidFile, SERuleFindingInvalidKind, SERuleFindingInvalidLine, SERuleFindingInvalidRuleId, SERuleFindingInvalidSubject

### Community 11 - "SEInvalidRulePageException"
Cohesion: 0.20
Nodes (6): SEInvalidRulePageException, SERulePageInvalidCheck, SERulePageInvalidId, SERulePageInvalidRule, SERulePageInvalidTitle, SERulePageInvalidWhy

### Community 12 - "SEInvalidRuleRenderingException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleRenderingException, SERuleRenderingInvalidBytesMax, SERuleRenderingInvalidCut, SERuleRenderingInvalidPath, SERuleRenderingInvalidText, SERuleRenderingInvalidTool

### Community 15 - "SEInvalidGapChangeException"
Cohesion: 0.23
Nodes (5): SEGapChangeInvalidFixPaths, SEGapChangeInvalidRuleIds, SEGapChangeInvalidTestPaths, SEGapChangeInvalidTestsPassingWithoutFix, SEInvalidGapChangeException

## Knowledge Gaps
- **26 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RuleReport` connect `RuleReport` to `EnforcementRegistry`, `pydantic`, `RuleEntry`, `RuleFinding`?**
  _High betweenness centrality (0.216) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `RuleEntry` (e.g. with `GapChange` and `EnforcementRegistry`) actually correct?**
  _`RuleEntry` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `EnforcementRegistry` be split into smaller, more focused modules?**
  _Cohesion score 0.10153846153846154 - nodes in this community are weakly interconnected._
- **Why does `EnforcementRegistry` connect `EnforcementRegistry` to `pydantic`, `RuleEntry`, `RuleReport`?**
  _High betweenness centrality (0.189) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `RuleReport` (e.g. with `RuleEntry` and `RuleFinding`) actually correct?**
  _`RuleReport` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `pydantic` be split into smaller, more focused modules?**
  _Cohesion score 0.11956521739130435 - nodes in this community are weakly interconnected._
- **Why does `RuleEntry` connect `RuleEntry` to `EnforcementRegistry`, `pydantic`, `RuleReport`, `GapChange`?**
  _High betweenness centrality (0.167) - this node is a cross-community bridge._