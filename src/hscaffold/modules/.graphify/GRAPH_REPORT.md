# Graph Report - modules

## Corpus Check
- 86 files · ~45,738 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 977 nodes · 1525 edges · 81 communities (9 shown, 72 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 31 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Toolset
- InterviewFile
- setup_errors.py
- LanguageStep
- Uninstall
- wizard.py
- lifecycle_errors.py
- InterviewRecordFile
- Interview
- AnswerRecorder
- WizardStep
- ManagementToolStep
- Doctor
- Upgrade
- UpgradeDiff
- pathlib
- AiToolStep
- LifecycleFlow
- GitHostStep
- MachineCheck
- TopicSelection
- ProjectStep
- topics
- topics
- interviews/exceptions/interview_errors.py
- DiagnosticPrinter
- PreviewScreen
- QuestionScreen
- WelcomeScreen
- ProposalScan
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
- `Upgrade` --uses--> `BackupFolder`  [INFERRED]
  lifecycle/upgrades/upgrade.py → lifecycle/backups/backup_folder.py

## Import Cycles
- None detected.

## Communities (81 total, 72 thin omitted)

### Community 0 - "Toolset"
Cohesion: 0.05
Nodes (3): Toolset, ScopeRender, InterviewSkillInstall

### Community 1 - "InterviewFile"
Cohesion: 0.06
Nodes (3): CatalogFile, FragmentFile, InterviewFile

### Community 2 - "setup_errors.py"
Cohesion: 0.07
Nodes (11): SESetupError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError, SESetupFolderUnwritableError, SESetupGitMissingError, SESetupInterviewAnswerInvalidError, SESetupNoAiToolError, SESetupNoPackError (+3 more)

### Community 8 - "lifecycle_errors.py"
Cohesion: 0.08
Nodes (14): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing, SEInterviewError (+6 more)

### Community 25 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 26 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 27 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordUnwritable, SEInterviewToolMissing, SEInterviewTopicUnknown

### Community 35 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 37 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **72 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `Upgrade`, `Interview`, `toolset.py`, `Doctor`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Uninstall` (e.g. with `BackupFolder` and `PreviewScreen`) actually correct?**
  _`Uninstall` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Toolset` be split into smaller, more focused modules?**
  _Cohesion score 0.054078014184397165 - nodes in this community are weakly interconnected._
- **Why does `SetupWizard` connect `wizard.py` to `setup_errors.py`, `LanguageStep`, `WizardStep`, `ManagementToolStep`, `AiToolStep`, `GitHostStep`, `MachineCheck`, `ProjectStep`, `WelcomeScreen`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Should `InterviewFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06262626262626263 - nodes in this community are weakly interconnected._
- **Why does `Upgrade` connect `Upgrade` to `Toolset`, `upgrade.py`, `UpgradeDiff`, `pathlib`, `LifecycleFlow`, `PreviewScreen`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Should `setup_errors.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07073170731707316 - nodes in this community are weakly interconnected._