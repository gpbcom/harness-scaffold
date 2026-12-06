# Graph Report - lifecycle

## Corpus Check
- 24 files · ~3,454 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 204 nodes · 269 edges · 24 communities (5 shown, 19 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ChangePreview
- Diagnostic
- SEInvalidChangePreviewException
- FileChange
- DoctorCheck
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- ScopeRoots
- SEInvalidFileChangeException
- CheckSection
- hscaffold_exceptions

## God Nodes (most connected - your core abstractions)
1. `ChangePreview` - 16 edges
2. `FileChange` - 12 edges
3. `Diagnostic` - 12 edges
4. `DoctorCheck` - 10 edges
5. `SEInvalidChangePreviewException` - 10 edges
6. `SEInvalidDoctorCheckException` - 8 edges
7. `SEInvalidDiagnosticException` - 8 edges
8. `ChangeKind` - 7 edges
9. `SEInvalidFileChangeException` - 6 edges
10. `ScopeRoots` - 6 edges

## Surprising Connections (you probably didn't know these)
- `ChangePreview` --uses--> `FileChange`  [INFERRED]
  previews/preview.py → changes/change.py
- `ChangePreview` --uses--> `ChangeKind`  [INFERRED]
  previews/preview.py → changes/enums.py
- `Diagnostic` --uses--> `DoctorCheck`  [INFERRED]
  doctors/diagnostics/doctor_diagnostic.py → doctors/checks/doctor_check.py
- `FileChange` --uses--> `ChangeKind`  [INFERRED]
  changes/change.py → changes/enums.py

## Import Cycles
- None detected.

## Communities (24 total, 19 thin omitted)

### Community 3 - "SEInvalidChangePreviewException"
Cohesion: 0.16
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 6 - "SEInvalidDoctorCheckException"
Cohesion: 0.20
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 7 - "SEInvalidDiagnosticException"
Cohesion: 0.20
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 9 - "SEInvalidFileChangeException"
Cohesion: 0.27
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 11 - "hscaffold_exceptions"
Cohesion: 0.28
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ChangePreview` connect `ChangePreview` to `doctor_diagnostic.py`, `FileChange`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `ChangePreview` (e.g. with `FileChange` and `ChangeKind`) actually correct?**
  _`ChangePreview` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `ChangePreview` be split into smaller, more focused modules?**
  _Cohesion score 0.11384615384615385 - nodes in this community are weakly interconnected._
- **Why does `Diagnostic` connect `Diagnostic` to `doctor_diagnostic.py`, `DoctorCheck`?**
  _High betweenness centrality (0.106) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `FileChange` (e.g. with `ChangeKind` and `ChangePreview`) actually correct?**
  _`FileChange` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Diagnostic` be split into smaller, more focused modules?**
  _Cohesion score 0.12987012987012986 - nodes in this community are weakly interconnected._
- **Why does `DoctorCheck` connect `DoctorCheck` to `Diagnostic`, `doctor_diagnostic.py`?**
  _High betweenness centrality (0.095) - this node is a cross-community bridge._