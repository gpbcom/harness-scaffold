# Graph Report - modules

## Corpus Check
- 44 files · ~12,913 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 499 nodes · 788 edges · 41 communities (3 shown, 38 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 18 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Toolset
- Uninstall
- lifecycle_errors.py
- InterviewRecordFile
- Interview
- AnswerRecorder
- Doctor
- Upgrade
- UpgradeDiff
- LifecycleFlow
- DiagnosticPrinter
- PreviewScreen
- QuestionScreen
- ProposalScan
- BackupFolder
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
9. `SELifecycleError` - 9 edges
10. `PreviewScreen` - 9 edges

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

## Communities (41 total, 38 thin omitted)

### Community 1 - "Toolset"
Cohesion: 0.05
Nodes (3): Toolset, ScopeRender, InterviewSkillInstall

### Community 3 - "lifecycle_errors.py"
Cohesion: 0.08
Nodes (14): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing, SEInterviewError (+6 more)

### Community 16 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **38 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolset` connect `Toolset` to `upgrade.py`, `Upgrade`, `Interview`, `Doctor`?**
  _High betweenness centrality (0.219) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Uninstall` (e.g. with `BackupFolder` and `PreviewScreen`) actually correct?**
  _`Uninstall` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `upgrade.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05512016718913271 - nodes in this community are weakly interconnected._
- **Why does `Interview` connect `Interview` to `upgrade.py`, `Toolset`, `InterviewRecordFile`, `AnswerRecorder`, `ProposalScan`?**
  _High betweenness centrality (0.189) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Toolset` (e.g. with `Doctor` and `ScopeRender`) actually correct?**
  _`Toolset` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `Toolset` be split into smaller, more focused modules?**
  _Cohesion score 0.054078014184397165 - nodes in this community are weakly interconnected._
- **Why does `Upgrade` connect `Upgrade` to `upgrade.py`, `Toolset`, `UpgradeDiff`, `LifecycleFlow`, `PreviewScreen`, `BackupFolder`?**
  _High betweenness centrality (0.183) - this node is a cross-community bridge._