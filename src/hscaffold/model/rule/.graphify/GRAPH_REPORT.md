# Graph Report - rule

## Corpus Check
- 44 files · ~6,710 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 359 nodes · 476 edges · 42 communities (10 shown, 32 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 8 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- EnforcementRegistry
- RuleEntry
- hscaffold_exception
- EnforcerKind
- RuleReport
- RuleFinding
- RulePage
- HookEvent
- SEInvalidRuleReportException
- RuleRendering
- SEInvalidRuleEntryException
- SEInvalidRuleFindingException
- SEInvalidHookEventException
- SEInvalidRuleRenderingException
- GapChange
- SEInvalidGapChangeException
- SEInvalidEnforcerException
- HookDecision
- SEInvalidHookDecisionException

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

## Communities (42 total, 32 thin omitted)

### Community 3 - "hscaffold_exception"
Cohesion: 0.12
Nodes (8): SEInvalidRulePageException, SERulePageInvalidCheck, SERulePageInvalidId, SERulePageInvalidRule, SERulePageInvalidTitle, SERulePageInvalidWhy, SEEnforcementRegistryInvalidRules, SEInvalidEnforcementRegistryException

### Community 4 - "EnforcerKind"
Cohesion: 0.13
Nodes (4): EnforcerKind, FindingKind, HookName, HookVerdict

### Community 9 - "SEInvalidRuleReportException"
Cohesion: 0.17
Nodes (7): SEInvalidRuleReportException, SERuleReportInvalidEntries, SERuleReportInvalidFindings, SERuleReportInvalidPageCount, SERuleReportInvalidRegistry, SERuleReportInvalidRegistryPath, SERuleReportInvalidStatementLinesMax

### Community 11 - "SEInvalidRuleEntryException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleEntryException, SERuleEntryInvalidId, SERuleEntryInvalidLine, SERuleEntryInvalidRetired, SERuleEntryInvalidStatement, SERuleEntryInvalidTitle

### Community 12 - "SEInvalidRuleFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleFindingException, SERuleFindingInvalidFile, SERuleFindingInvalidKind, SERuleFindingInvalidLine, SERuleFindingInvalidRuleId, SERuleFindingInvalidSubject

### Community 13 - "SEInvalidHookEventException"
Cohesion: 0.20
Nodes (6): SEHookEventInvalidAgentId, SEHookEventInvalidCwd, SEHookEventInvalidName, SEHookEventInvalidPaths, SEHookEventInvalidTool, SEInvalidHookEventException

### Community 14 - "SEInvalidRuleRenderingException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleRenderingException, SERuleRenderingInvalidBytesMax, SERuleRenderingInvalidCut, SERuleRenderingInvalidPath, SERuleRenderingInvalidText, SERuleRenderingInvalidTool

### Community 16 - "SEInvalidGapChangeException"
Cohesion: 0.23
Nodes (5): SEGapChangeInvalidFixPaths, SEGapChangeInvalidRuleIds, SEGapChangeInvalidTestPaths, SEGapChangeInvalidTestsPassingWithoutFix, SEInvalidGapChangeException

### Community 17 - "SEInvalidEnforcerException"
Cohesion: 0.27
Nodes (4): SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidWhat, SEInvalidEnforcerException

### Community 19 - "SEInvalidHookDecisionException"
Cohesion: 0.32
Nodes (3): SEHookDecisionInvalidMessages, SEHookDecisionInvalidVerdict, SEInvalidHookDecisionException

## Knowledge Gaps
- **32 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RuleReport` connect `RuleReport` to `pydantic`, `EnforcementRegistry`, `RuleEntry`, `RuleFinding`?**
  _High betweenness centrality (0.170) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `RuleEntry` (e.g. with `GapChange` and `EnforcementRegistry`) actually correct?**
  _`RuleEntry` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `pydantic` be split into smaller, more focused modules?**
  _Cohesion score 0.09655172413793103 - nodes in this community are weakly interconnected._
- **Why does `EnforcementRegistry` connect `EnforcementRegistry` to `pydantic`, `RuleEntry`, `RuleReport`?**
  _High betweenness centrality (0.147) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `RuleReport` (e.g. with `RuleEntry` and `RuleFinding`) actually correct?**
  _`RuleReport` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `EnforcementRegistry` be split into smaller, more focused modules?**
  _Cohesion score 0.10153846153846154 - nodes in this community are weakly interconnected._
- **Why does `RuleEntry` connect `RuleEntry` to `pydantic`, `EnforcementRegistry`, `RuleReport`, `GapChange`?**
  _High betweenness centrality (0.133) - this node is a cross-community bridge._