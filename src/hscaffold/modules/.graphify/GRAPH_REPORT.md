# Graph Report - modules

## Corpus Check
- 58 files · ~37,613 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 654 nodes · 998 edges · 54 communities (8 shown, 46 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 19 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Toolset
- Uninstall
- Interview
- Upgrade
- InterviewRecordFile
- AnswerRecorder
- InterviewFile
- Doctor
- FragmentFile
- UpgradeDiff
- LifecycleFlow
- TopicSelection
- setup/exceptions/interview_errors.py
- lifecycle_errors.py
- topics
- topics
- interviews/exceptions/interview_errors.py
- DiagnosticPrinter
- PreviewScreen
- QuestionScreen
- ProposalScan
- rows
- markers

## God Nodes (most connected - your core abstractions)
1. `Uninstall` - 18 edges
2. `Toolset` - 17 edges
3. `InterviewRecordFile` - 16 edges
4. `Upgrade` - 14 edges
5. `AnswerRecorder` - 14 edges
6. `Doctor` - 13 edges
7. `Interview` - 13 edges
8. `LifecycleFlow` - 12 edges
9. `InterviewFile` - 11 edges
10. `SELifecycleError` - 9 edges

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

## Communities (54 total, 46 thin omitted)

### Community 1 - "Toolset"
Cohesion: 0.05
Nodes (3): Toolset, ScopeRender, InterviewSkillInstall

### Community 13 - "setup/exceptions/interview_errors.py"
Cohesion: 0.16
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 15 - "lifecycle_errors.py"
Cohesion: 0.17
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 16 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 17 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 18 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordUnwritable, SEInterviewToolMissing, SEInterviewTopicUnknown

### Community 23 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 24 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **46 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `Doctor`, `upgrade.py`, `Interview`, `Upgrade`?**
  _High betweenness centrality (0.143) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Uninstall` (e.g. with `BackupFolder` and `PreviewScreen`) actually correct?**
  _`Uninstall` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `upgrade.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05590386624869383 - nodes in this community are weakly interconnected._
- **Why does `Interview` connect `Interview` to `upgrade.py`, `Toolset`, `InterviewRecordFile`, `AnswerRecorder`, `ProposalScan`?**
  _High betweenness centrality (0.118) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Toolset` (e.g. with `Doctor` and `ScopeRender`) actually correct?**
  _`Toolset` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `Toolset` be split into smaller, more focused modules?**
  _Cohesion score 0.054078014184397165 - nodes in this community are weakly interconnected._
- **Why does `Upgrade` connect `Upgrade` to `upgrade.py`, `Toolset`, `UpgradeDiff`, `LifecycleFlow`, `PreviewScreen`?**
  _High betweenness centrality (0.117) - this node is a cross-community bridge._