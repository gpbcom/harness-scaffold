# Graph Report - modules

## Corpus Check
- 92 files · ~47,687 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1055 nodes · 1650 edges · 85 communities (12 shown, 73 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 32 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Toolset
- Interview
- InterviewFile
- SESetupError
- SetupWizard
- LanguageStep
- .confirm
- Uninstall
- Upgrade
- InterviewRecordFile
- AnswerRecorder
- SummaryBuilder
- WizardStep
- ManagementToolStep
- Doctor
- UpgradeDiff
- AiToolStep
- LifecycleFlow
- GitHostStep
- MachineCheck
- TopicSelection
- ProjectStep
- lifecycle_errors.py
- topics
- topics
- DiagnosticPrinter
- PreviewScreen
- QuestionScreen
- SEInterviewError
- SEInterviewError
- CoverageFile
- rows
- markers

## God Nodes (most connected - your core abstractions)
1. `Uninstall` - 18 edges
2. `Toolset` - 17 edges
3. `InterviewRecordFile` - 16 edges
4. `SetupWizard` - 16 edges
5. `WizardStep` - 15 edges
6. `Upgrade` - 14 edges
7. `AnswerRecorder` - 14 edges
8. `Doctor` - 13 edges
9. `Interview` - 13 edges
10. `LanguageStep` - 13 edges

## Surprising Connections (you probably didn't know these)
- `Interview` --uses--> `Toolset`  [INFERRED]
  setup/interviews/interview.py → lifecycle/toolsets/toolset.py
- `InterviewSkillInstall` --uses--> `Toolset`  [INFERRED]
  setup/interviews/skills/interview_skill_install.py → lifecycle/toolsets/toolset.py
- `InterviewSkillInstall` --uses--> `ScopeRender`  [INFERRED]
  setup/interviews/skills/interview_skill_install.py → lifecycle/upgrades/upgrade_scope_render.py
- `Uninstall` --uses--> `BackupFolder`  [INFERRED]
  lifecycle/uninstalls/uninstall.py → lifecycle/backups/backup_folder.py
- `Doctor` --uses--> `DiagnosticPrinter`  [INFERRED]
  lifecycle/doctors/doctor.py → lifecycle/doctors/doctor_diagnostic.py

## Import Cycles
- None detected.

## Communities (85 total, 73 thin omitted)

### Community 0 - "Toolset"
Cohesion: 0.05
Nodes (3): Toolset, ScopeRender, InterviewSkillInstall

### Community 1 - "Interview"
Cohesion: 0.05
Nodes (3): Interview, ProposalScan, QuestionSource

### Community 2 - "InterviewFile"
Cohesion: 0.06
Nodes (3): CatalogFile, FragmentFile, InterviewFile

### Community 4 - "SESetupError"
Cohesion: 0.06
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 5 - "SetupWizard"
Cohesion: 0.06
Nodes (3): FolderCheck, WelcomeScreen, SetupWizard

### Community 27 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 28 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 29 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 33 - "SEInterviewError"
Cohesion: 0.13
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 34 - "SEInterviewError"
Cohesion: 0.13
Nodes (7): SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordUnwritable, SEInterviewToolMissing, SEInterviewTopicUnknown

### Community 38 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 39 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **73 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Upgrade` connect `Upgrade` to `Toolset`, `upgrade.py`, `UpgradeDiff`, `LifecycleFlow`, `PreviewScreen`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Uninstall` (e.g. with `BackupFolder` and `PreviewScreen`) actually correct?**
  _`Uninstall` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Toolset` be split into smaller, more focused modules?**
  _Cohesion score 0.054078014184397165 - nodes in this community are weakly interconnected._
- **Why does `Toolset` connect `Toolset` to `Doctor`, `language_step.py`, `Upgrade`, `Interview`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Should `Interview` be split into smaller, more focused modules?**
  _Cohesion score 0.05217391304347826 - nodes in this community are weakly interconnected._
- **Why does `Uninstall` connect `Uninstall` to `Upgrade`, `PreviewScreen`, `LifecycleFlow`, `upgrade.py`?**
  _High betweenness centrality (0.068) - this node is a cross-community bridge._
- **Should `InterviewFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06262626262626263 - nodes in this community are weakly interconnected._