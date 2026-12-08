# Graph Report - setup

## Corpus Check
- 27 files · ~3,736 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 216 nodes · 273 edges · 27 communities (7 shown, 20 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SetupSummary
- CheckResult
- SEInvalidSetupSummaryException
- LanguageChoice
- SummaryFileGroup
- WizardAnswers
- SEInvalidCheckResultException
- SEInvalidSummaryFileGroupException
- summaries/enums.py
- hscaffold_exceptions
- SummaryClash
- SEInvalidSummaryClashException
- SEInvalidWizardAnswersException

## God Nodes (most connected - your core abstractions)
1. `SetupSummary` - 14 edges
2. `LanguageChoice` - 9 edges
3. `SEInvalidSetupSummaryException` - 9 edges
4. `CheckResult` - 8 edges
5. `SummaryFileGroup` - 8 edges
6. `SEInvalidCheckResultException` - 7 edges
7. `SummaryClash` - 7 edges
8. `SEInvalidSummaryFileGroupException` - 7 edges
9. `WizardAnswers` - 7 edges
10. `CheckStatus` - 6 edges

## Surprising Connections (you probably didn't know these)
- `WizardAnswers` --uses--> `LanguageChoice`  [INFERRED]
  wizard_answers/wizard_answers.py → language_choices/language_choice.py
- `SetupSummary` --uses--> `SummaryClash`  [INFERRED]
  summaries/summary.py → summaries/clashes/summary_clash.py
- `SetupSummary` --uses--> `SummaryFileGroup`  [INFERRED]
  summaries/summary.py → summaries/file_groups/summary_file_group.py
- `CheckResult` --uses--> `CheckStatus`  [INFERRED]
  check_results/check_result.py → check_results/enums.py

## Import Cycles
- None detected.

## Communities (27 total, 20 thin omitted)

### Community 3 - "SEInvalidSetupSummaryException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupSummaryException, SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings

### Community 7 - "SEInvalidCheckResultException"
Cohesion: 0.23
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 8 - "SEInvalidSummaryFileGroupException"
Cohesion: 0.23
Nodes (5): SEInvalidSummaryFileGroupException, SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep

### Community 9 - "summaries/enums.py"
Cohesion: 0.25
Nodes (3): SummaryChoice, SummaryGroupKind, SummaryStep

### Community 10 - "hscaffold_exceptions"
Cohesion: 0.24
Nodes (4): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain

### Community 12 - "SEInvalidSummaryClashException"
Cohesion: 0.27
Nodes (4): SEInvalidSummaryClashException, SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

### Community 13 - "SEInvalidWizardAnswersException"
Cohesion: 0.27
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

## Knowledge Gaps
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CheckResult` connect `CheckResult` to `wizard_answers.py`?**
  _High betweenness centrality (0.121) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `SetupSummary` (e.g. with `SummaryClash` and `SummaryFileGroup`) actually correct?**
  _`SetupSummary` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `wizard_answers.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10333333333333333 - nodes in this community are weakly interconnected._
- **Why does `SetupSummary` connect `SetupSummary` to `wizard_answers.py`, `SummaryClash`, `SummaryFileGroup`?**
  _High betweenness centrality (0.116) - this node is a cross-community bridge._
- **Should `SetupSummary` be split into smaller, more focused modules?**
  _Cohesion score 0.12648221343873517 - nodes in this community are weakly interconnected._
- **Why does `LanguageChoice` connect `LanguageChoice` to `wizard_answers.py`, `WizardAnswers`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._