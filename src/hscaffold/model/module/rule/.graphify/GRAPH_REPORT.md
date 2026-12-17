# Graph Report - rule

## Corpus Check
- 70 files · ~11,273 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 593 nodes · 798 edges · 60 communities (16 shown, 44 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 14 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- RuleReport
- RuleDefinition
- Enforcer
- hscaffold_core_exception
- EnforcerKind
- EnforcerCommand
- RuleEntry
- SEInvalidEnforcerException
- EnforcerPattern
- SEInvalidRuleReportException
- RulePage
- SEInvalidEnforcerCommandException
- HookEvent
- RuleRendering
- SEInvalidRuleDefinitionException
- SEInvalidRuleEntryException
- SEInvalidRuleFindingException
- SEInvalidHookEventException
- SEInvalidRulePageException
- SEInvalidRuleRenderingException
- GapChange
- EnforcerOutcome
- SEInvalidEnforcerPatternException
- SEInvalidRuleExamplesException
- SEInvalidRuleScopeException

## God Nodes (most connected - your core abstractions)
1. `Enforcer` - 19 edges
2. `RuleReport` - 19 edges
3. `RuleEntry` - 17 edges
4. `RuleDefinition` - 16 edges
5. `RuleFinding` - 13 edges
6. `EnforcerCommand` - 12 edges
7. `SEInvalidEnforcerException` - 12 edges
8. `EnforcementRegistry` - 12 edges
9. `SEInvalidRuleReportException` - 11 edges
10. `SEInvalidEnforcerCommandException` - 9 edges

## Surprising Connections (you probably didn't know these)
- `RuleDefinition` --uses--> `Enforcer`  [INFERRED]
  definition/definition.py → enforcer/enforcer.py
- `RuleDefinition` --uses--> `RuleEntry`  [INFERRED]
  definition/definition.py → entry/entry.py
- `RuleReport` --uses--> `RuleDefinition`  [INFERRED]
  report/report.py → definition/definition.py
- `GapChange` --uses--> `RuleEntry`  [INFERRED]
  gap/change.py → entry/entry.py
- `EnforcementRegistry` --uses--> `RuleEntry`  [INFERRED]
  registry/registry.py → entry/entry.py

## Import Cycles
- None detected.

## Communities (60 total, 44 thin omitted)

### Community 2 - "RuleDefinition"
Cohesion: 0.07
Nodes (3): RuleDefinition, RuleExamples, RuleScope

### Community 4 - "hscaffold_core_exception"
Cohesion: 0.07
Nodes (13): SEEnforcerOutcomeInvalidFailed, SEEnforcerOutcomeInvalidFiles, SEInvalidEnforcerOutcomeException, SEGapChangeInvalidFixPaths, SEGapChangeInvalidRuleIds, SEGapChangeInvalidTestPaths, SEGapChangeInvalidTestsPassingWithoutFix, SEInvalidGapChangeException (+5 more)

### Community 5 - "EnforcerKind"
Cohesion: 0.07
Nodes (6): EnforcerKind, FindingKind, RuleSeverity, HookDecision, HookName, HookVerdict

### Community 8 - "SEInvalidEnforcerException"
Cohesion: 0.13
Nodes (10): SEEnforcerInvalidCommand, SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidPattern, SEEnforcerInvalidWhat, SEEnforcerMisplacedField, SEEnforcerNoCommand, SEEnforcerNoPath (+2 more)

### Community 9 - "EnforcerPattern"
Cohesion: 0.14
Nodes (3): PatternPresence, PatternTarget, EnforcerPattern

### Community 10 - "SEInvalidRuleReportException"
Cohesion: 0.14
Nodes (9): SEInvalidRuleReportException, SERuleReportInvalidDefinitions, SERuleReportInvalidEntries, SERuleReportInvalidFindings, SERuleReportInvalidPageCount, SERuleReportInvalidQuestions, SERuleReportInvalidRegistry, SERuleReportInvalidRegistryPath (+1 more)

### Community 12 - "SEInvalidEnforcerCommandException"
Cohesion: 0.17
Nodes (7): SEEnforcerCommandInvalidFileKey, SEEnforcerCommandInvalidFilePattern, SEEnforcerCommandInvalidLine, SEEnforcerCommandInvalidOutput, SEEnforcerCommandNoFileKey, SEEnforcerCommandNoFilePattern, SEInvalidEnforcerCommandException

### Community 15 - "SEInvalidRuleDefinitionException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleDefinitionException, SERuleDefinitionInvalidEnforcers, SERuleDefinitionInvalidExamples, SERuleDefinitionInvalidId, SERuleDefinitionInvalidScope, SERuleDefinitionInvalidSeverity

### Community 16 - "SEInvalidRuleEntryException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleEntryException, SERuleEntryInvalidId, SERuleEntryInvalidLine, SERuleEntryInvalidRetired, SERuleEntryInvalidStatement, SERuleEntryInvalidTitle

### Community 17 - "SEInvalidRuleFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleFindingException, SERuleFindingInvalidFile, SERuleFindingInvalidKind, SERuleFindingInvalidLine, SERuleFindingInvalidRuleId, SERuleFindingInvalidSubject

### Community 18 - "SEInvalidHookEventException"
Cohesion: 0.20
Nodes (6): SEHookEventInvalidAgentId, SEHookEventInvalidCwd, SEHookEventInvalidName, SEHookEventInvalidPaths, SEHookEventInvalidTool, SEInvalidHookEventException

### Community 19 - "SEInvalidRulePageException"
Cohesion: 0.20
Nodes (6): SEInvalidRulePageException, SERulePageInvalidCheck, SERulePageInvalidId, SERulePageInvalidRule, SERulePageInvalidTitle, SERulePageInvalidWhy

### Community 20 - "SEInvalidRuleRenderingException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleRenderingException, SERuleRenderingInvalidBytesMax, SERuleRenderingInvalidCut, SERuleRenderingInvalidPath, SERuleRenderingInvalidText, SERuleRenderingInvalidTool

### Community 23 - "SEInvalidEnforcerPatternException"
Cohesion: 0.27
Nodes (4): SEEnforcerPatternInvalidExpression, SEEnforcerPatternInvalidPresence, SEEnforcerPatternInvalidTarget, SEInvalidEnforcerPatternException

### Community 24 - "SEInvalidRuleExamplesException"
Cohesion: 0.27
Nodes (4): SEInvalidRuleExamplesException, SERuleExamplesInvalidBroken, SERuleExamplesInvalidClean, SERuleExamplesSamePath

### Community 25 - "SEInvalidRuleScopeException"
Cohesion: 0.32
Nodes (3): SEInvalidRuleScopeException, SERuleScopeInvalidLanguages, SERuleScopeInvalidPaths

## Knowledge Gaps
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RuleDefinition` connect `RuleDefinition` to `pydantic`, `RuleReport`, `Enforcer`, `RuleEntry`?**
  _High betweenness centrality (0.153) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Enforcer` (e.g. with `RuleDefinition` and `EnforcerCommand`) actually correct?**
  _`Enforcer` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `pydantic` be split into smaller, more focused modules?**
  _Cohesion score 0.0636734693877551 - nodes in this community are weakly interconnected._
- **Why does `Enforcer` connect `Enforcer` to `pydantic`, `EnforcerPattern`, `RuleDefinition`, `EnforcerCommand`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `RuleReport` (e.g. with `RuleDefinition` and `RuleEntry`) actually correct?**
  _`RuleReport` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `RuleReport` be split into smaller, more focused modules?**
  _Cohesion score 0.07781649245063879 - nodes in this community are weakly interconnected._
- **Why does `RuleReport` connect `RuleReport` to `pydantic`, `RuleDefinition`, `Enforcer`, `RuleEntry`?**
  _High betweenness centrality (0.116) - this node is a cross-community bridge._