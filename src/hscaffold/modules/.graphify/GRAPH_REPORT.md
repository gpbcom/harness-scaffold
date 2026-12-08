# Graph Report - modules

## Corpus Check
- 111 files · ~51,231 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1217 nodes · 1904 edges · 98 communities (18 shown, 80 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 40 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SetupSequence
- Upgrade
- Toolset
- WizardStep
- Interview
- setup/exceptions/interview_errors.py
- setup_errors.py
- SetupStateFile
- SetupWizard
- LanguageStep
- Uninstall
- .confirm
- InterviewRecordFile
- AnswerRecorder
- SummaryBuilder
- InterviewFile
- ManagementToolStep
- Doctor
- topic_selection.py
- UpgradeDiff
- AiToolStep
- LifecycleFlow
- GitHostStep
- MachineCheck
- lifecycle_errors.py
- topics
- topics
- interviews/exceptions/interview_errors.py
- DiagnosticPrinter
- QuestionScreen
- setup_state_file_errors.py
- hscaffold_exceptions
- hscaffold_exceptions_enums
- setup_sequence_errors.py
- rows
- markers

## God Nodes (most connected - your core abstractions)
1. `Uninstall` - 18 edges
2. `Toolset` - 17 edges
3. `InterviewRecordFile` - 16 edges
4. `SetupStateFile` - 16 edges
5. `SetupWizard` - 16 edges
6. `WizardStep` - 15 edges
7. `Upgrade` - 14 edges
8. `AnswerRecorder` - 14 edges
9. `Doctor` - 13 edges
10. `Interview` - 13 edges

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

## Communities (98 total, 80 thin omitted)

### Community 0 - "SetupSequence"
Cohesion: 0.05
Nodes (4): ResumeOutcome, SetupResume, SetupSequence, SetupStepRunner

### Community 1 - "Upgrade"
Cohesion: 0.05
Nodes (3): BackupFolder, PreviewScreen, Upgrade

### Community 2 - "Toolset"
Cohesion: 0.05
Nodes (3): Toolset, ScopeRender, InterviewSkillInstall

### Community 3 - "WizardStep"
Cohesion: 0.05
Nodes (3): ModuleStep, ProjectStep, WizardStep

### Community 4 - "Interview"
Cohesion: 0.05
Nodes (3): Interview, ProposalScan, QuestionSource

### Community 5 - "setup/exceptions/interview_errors.py"
Cohesion: 0.06
Nodes (9): CatalogFile, SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch (+1 more)

### Community 6 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 9 - "SetupWizard"
Cohesion: 0.06
Nodes (3): FolderCheck, WelcomeScreen, SetupWizard

### Community 29 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 30 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 31 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 32 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordUnwritable, SEInterviewToolMissing, SEInterviewTopicUnknown

### Community 36 - "setup_state_file_errors.py"
Cohesion: 0.23
Nodes (5): SESetupStateFileError, SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable

### Community 37 - "hscaffold_exceptions"
Cohesion: 0.24
Nodes (4): SESetupResumeConfigChanged, SESetupResumeError, SESetupResumeFinished, SESetupResumeStateDamaged

### Community 39 - "hscaffold_exceptions_enums"
Cohesion: 0.28
Nodes (3): SEAtomicWriteError, SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable

### Community 40 - "setup_sequence_errors.py"
Cohesion: 0.32
Nodes (3): SESetupSequenceConfigUnreadable, SESetupSequenceError, SESetupSequenceStepFailed

### Community 42 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 43 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **80 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Upgrade` connect `Upgrade` to `LifecycleFlow`, `Toolset`, `upgrade.py`, `UpgradeDiff`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Uninstall` (e.g. with `BackupFolder` and `PreviewScreen`) actually correct?**
  _`Uninstall` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `SetupSequence` be split into smaller, more focused modules?**
  _Cohesion score 0.05101327742837177 - nodes in this community are weakly interconnected._
- **Why does `Toolset` connect `Toolset` to `Upgrade`, `Doctor`, `Interview`, `hscaffold_terminal_consoles_console`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Should `Upgrade` be split into smaller, more focused modules?**
  _Cohesion score 0.05319148936170213 - nodes in this community are weakly interconnected._
- **Why does `Uninstall` connect `Uninstall` to `LifecycleFlow`, `Upgrade`, `upgrade.py`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Should `Toolset` be split into smaller, more focused modules?**
  _Cohesion score 0.054078014184397165 - nodes in this community are weakly interconnected._