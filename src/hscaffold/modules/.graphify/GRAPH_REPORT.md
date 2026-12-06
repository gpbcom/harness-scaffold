# Graph Report - modules

## Corpus Check
- 27 files · ~7,565 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 299 nodes · 463 edges · 27 communities (1 shown, 26 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Uninstall
- Toolset
- Doctor
- Upgrade
- UpgradeDiff
- LifecycleFlow
- lifecycle_errors.py
- DiagnosticPrinter
- PreviewScreen
- BackupFolder

## God Nodes (most connected - your core abstractions)
1. `Uninstall` - 18 edges
2. `Upgrade` - 14 edges
3. `Doctor` - 13 edges
4. `Toolset` - 13 edges
5. `LifecycleFlow` - 12 edges
6. `SELifecycleError` - 9 edges
7. `PreviewScreen` - 9 edges
8. `UpgradeDiff` - 9 edges
9. `DiagnosticPrinter` - 8 edges
10. `BackupFolder` - 6 edges

## Surprising Connections (you probably didn't know these)
- `Uninstall` --uses--> `BackupFolder`  [INFERRED]
  lifecycle/uninstalls/uninstall.py → lifecycle/backups/backup_folder.py
- `Upgrade` --uses--> `BackupFolder`  [INFERRED]
  lifecycle/upgrades/upgrade.py → lifecycle/backups/backup_folder.py
- `Doctor` --uses--> `DiagnosticPrinter`  [INFERRED]
  lifecycle/doctors/doctor.py → lifecycle/doctors/doctor_diagnostic.py
- `Doctor` --uses--> `Toolset`  [INFERRED]
  lifecycle/doctors/doctor.py → lifecycle/toolsets/toolset.py
- `Uninstall` --uses--> `PreviewScreen`  [INFERRED]
  lifecycle/uninstalls/uninstall.py → lifecycle/previews/preview_screen.py

## Import Cycles
- None detected.

## Communities (27 total, 26 thin omitted)

### Community 7 - "lifecycle_errors.py"
Cohesion: 0.16
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

## Knowledge Gaps
- **26 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Upgrade` connect `Upgrade` to `upgrade.py`, `Toolset`, `UpgradeDiff`, `LifecycleFlow`, `PreviewScreen`, `BackupFolder`?**
  _High betweenness centrality (0.314) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Uninstall` (e.g. with `BackupFolder` and `PreviewScreen`) actually correct?**
  _`Uninstall` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `upgrade.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07615018508725542 - nodes in this community are weakly interconnected._
- **Why does `Uninstall` connect `Uninstall` to `upgrade.py`, `PreviewScreen`, `BackupFolder`, `LifecycleFlow`?**
  _High betweenness centrality (0.228) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Upgrade` (e.g. with `BackupFolder` and `PreviewScreen`) actually correct?**
  _`Upgrade` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `Uninstall` be split into smaller, more focused modules?**
  _Cohesion score 0.09047619047619047 - nodes in this community are weakly interconnected._
- **Why does `LifecycleFlow` connect `LifecycleFlow` to `upgrade.py`, `Uninstall`, `Doctor`, `Upgrade`?**
  _High betweenness centrality (0.223) - this node is a cross-community bridge._