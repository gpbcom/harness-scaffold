# Graph Report - setup

## Corpus Check
- 66 files · ~39,952 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 783 nodes · 1176 edges · 64 communities (6 shown, 58 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 19 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- LanguageStep
- .confirm
- exceptions/interview_errors.py
- Interview
- InterviewRecordFile
- WizardStep
- AnswerRecorder
- SummaryBuilder
- InterviewFile
- ManagementToolStep
- FragmentFile
- AiToolStep
- SetupWizard
- setup_errors.py
- GitHostStep
- MachineCheck
- InterviewAnswers
- TopicSelection
- ProjectStep
- topics
- topics
- QuestionScreen
- .skill_files
- WelcomeScreen
- ProposalScan
- rows
- markers

## God Nodes (most connected - your core abstractions)
1. `InterviewRecordFile` - 16 edges
2. `SetupWizard` - 16 edges
3. `WizardStep` - 15 edges
4. `AnswerRecorder` - 14 edges
5. `LanguageStep` - 13 edges
6. `AiToolStep` - 12 edges
7. `SESetupError` - 12 edges
8. `Interview` - 12 edges
9. `ManagementToolStep` - 12 edges
10. `InterviewFile` - 11 edges

## Surprising Connections (you probably didn't know these)
- `SetupWizard` --uses--> `AiToolStep`  [INFERRED]
  wizards/wizard.py → ai_tools/ai_tool_step.py
- `SetupWizard` --uses--> `GitHostStep`  [INFERRED]
  wizards/wizard.py → git_hosts/git_host_step.py
- `SetupWizard` --uses--> `InterviewAnswers`  [INFERRED]
  wizards/wizard.py → interviews/interview_answers.py
- `SetupWizard` --uses--> `LanguageStep`  [INFERRED]
  wizards/wizard.py → languages/language_step.py
- `SetupWizard` --uses--> `MachineCheck`  [INFERRED]
  wizards/wizard.py → machines/machine_check.py

## Import Cycles
- None detected.

## Communities (64 total, 58 thin omitted)

### Community 3 - "exceptions/interview_errors.py"
Cohesion: 0.08
Nodes (14): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch, SEInterviewError (+6 more)

### Community 15 - "setup_errors.py"
Cohesion: 0.13
Nodes (10): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+2 more)

### Community 22 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 23 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 32 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 33 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **58 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SetupWizard` connect `SetupWizard` to `LanguageStep`, `WizardStep`, `ManagementToolStep`, `AiToolStep`, `GitHostStep`, `MachineCheck`, `InterviewAnswers`, `ProjectStep`, `WelcomeScreen`, `wizard.py`?**
  _High betweenness centrality (0.096) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `SetupWizard` (e.g. with `AiToolStep` and `FolderCheck`) actually correct?**
  _`SetupWizard` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `LanguageStep` be split into smaller, more focused modules?**
  _Cohesion score 0.07539118065433854 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `typing`, `Interview`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Should `language_step.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13109243697478992 - nodes in this community are weakly interconnected._
- **Why does `AnswerRecorder` connect `AnswerRecorder` to `typing`, `Interview`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Should `.confirm` be split into smaller, more focused modules?**
  _Cohesion score 0.08067226890756303 - nodes in this community are weakly interconnected._