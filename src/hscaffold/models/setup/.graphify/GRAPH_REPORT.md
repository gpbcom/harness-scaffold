# Graph Report - setup

## Corpus Check
- 36 files · ~6,174 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 337 nodes · 450 edges · 33 communities (8 shown, 25 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SetupStep
- LanguageChoice
- SetupState
- SetupSummary
- hscaffold_exceptions
- CheckResult
- SetupStepState
- SEInvalidSetupStepException
- SEInvalidSetupStateException
- SEInvalidSetupSummaryException
- SummaryFileGroup
- SEInvalidCheckResultException
- SEInvalidSummaryFileGroupException
- SummaryClash
- SEInvalidWizardAnswersException

## God Nodes (most connected - your core abstractions)
1. `SetupStep` - 26 edges
2. `SetupState` - 14 edges
3. `SetupSummary` - 14 edges
4. `SEInvalidSetupStepException` - 11 edges
5. `LanguageChoice` - 9 edges
6. `SEInvalidSetupStateException` - 9 edges
7. `SEInvalidSetupSummaryException` - 9 edges
8. `CheckResult` - 8 edges
9. `SummaryFileGroup` - 8 edges
10. `SEInvalidCheckResultException` - 7 edges

## Surprising Connections (you probably didn't know these)
- `SetupState` --uses--> `SetupStep`  [INFERRED]
  states/state.py → steps/step.py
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

## Communities (33 total, 25 thin omitted)

### Community 5 - "hscaffold_exceptions"
Cohesion: 0.12
Nodes (8): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain, SEInvalidSummaryClashException, SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

### Community 7 - "SetupStepState"
Cohesion: 0.13
Nodes (5): SetupStepKind, SetupStepState, SummaryChoice, SummaryGroupKind, SummaryStep

### Community 8 - "SEInvalidSetupStepException"
Cohesion: 0.14
Nodes (9): SEInvalidSetupStepException, SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState (+1 more)

### Community 9 - "SEInvalidSetupStateException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupStateException, SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep

### Community 10 - "SEInvalidSetupSummaryException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupSummaryException, SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings

### Community 12 - "SEInvalidCheckResultException"
Cohesion: 0.23
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 13 - "SEInvalidSummaryFileGroupException"
Cohesion: 0.23
Nodes (5): SEInvalidSummaryFileGroupException, SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep

### Community 15 - "SEInvalidWizardAnswersException"
Cohesion: 0.27
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

## Knowledge Gaps
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SetupStep` connect `SetupStep` to `wizard_answers.py`, `SetupState`, `SetupStepState`?**
  _High betweenness centrality (0.129) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `SetupSummary` (e.g. with `SummaryClash` and `SummaryFileGroup`) actually correct?**
  _`SetupSummary` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `SetupStep` be split into smaller, more focused modules?**
  _Cohesion score 0.08819345661450925 - nodes in this community are weakly interconnected._
- **Why does `SetupSummary` connect `SetupSummary` to `wizard_answers.py`, `SummaryFileGroup`, `SummaryClash`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._
- **Should `wizard_answers.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09523809523809523 - nodes in this community are weakly interconnected._
- **Should `LanguageChoice` be split into smaller, more focused modules?**
  _Cohesion score 0.10153846153846154 - nodes in this community are weakly interconnected._
- **Should `SetupState` be split into smaller, more focused modules?**
  _Cohesion score 0.09846153846153846 - nodes in this community are weakly interconnected._