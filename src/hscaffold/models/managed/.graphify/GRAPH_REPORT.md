# Graph Report - managed

## Corpus Check
- 43 files · ~5,669 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 321 nodes · 408 edges · 38 communities (10 shown, 28 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Manifest
- DriftFinding
- SEInvalidManagedFileException
- ManagedFile
- hscaffold_exceptions
- PackOwnership
- SEInvalidManifestException
- OverrideReport
- ManagedFileKind
- RenderedFile
- SEInvalidOverrideReportException
- Template
- Override
- SEInvalidDriftFindingException
- SEInvalidRenderedFileException
- SEInvalidTemplateException
- SEInvalidPackOwnershipException

## God Nodes (most connected - your core abstractions)
1. `Manifest` - 12 edges
2. `ManagedFile` - 11 edges
3. `DriftFinding` - 10 edges
4. `SEInvalidManagedFileException` - 9 edges
5. `SEInvalidManifestException` - 9 edges
6. `PackOwnership` - 9 edges
7. `DriftReport` - 8 edges
8. `OverrideReport` - 8 edges
9. `DriftState` - 7 edges
10. `SEInvalidOverrideReportException` - 7 edges

## Surprising Connections (you probably didn't know these)
- `ManifestEntry` --inherits--> `ManagedFile`  [EXTRACTED]
  manifests/entries/manifest_entry.py → managed_files/managed_file.py
- `SEInvalidManifestEntryException` --inherits--> `SEInvalidManagedFileException`  [EXTRACTED]
  manifests/entries/exceptions/manifest_entry_exceptions.py → managed_files/exceptions/managed_file_exceptions.py
- `DriftFinding` --uses--> `DriftState`  [INFERRED]
  drift/findings/drift_finding.py → drift/findings/enums.py
- `DriftReport` --uses--> `DriftFinding`  [INFERRED]
  drift/reports/drift_report.py → drift/findings/drift_finding.py
- `DriftReport` --uses--> `DriftState`  [INFERRED]
  drift/reports/drift_report.py → drift/findings/enums.py

## Import Cycles
- None detected.

## Communities (38 total, 28 thin omitted)

### Community 1 - "DriftFinding"
Cohesion: 0.10
Nodes (3): DriftFinding, DriftState, DriftReport

### Community 3 - "SEInvalidManagedFileException"
Cohesion: 0.13
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 5 - "hscaffold_exceptions"
Cohesion: 0.15
Nodes (6): SEDriftReportInvalidFindings, SEInvalidDriftReportException, SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 7 - "SEInvalidManifestException"
Cohesion: 0.17
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 9 - "ManagedFileKind"
Cohesion: 0.16
Nodes (3): ManagedFileKind, OverrideFormat, OverrideMode

### Community 11 - "SEInvalidOverrideReportException"
Cohesion: 0.23
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 14 - "SEInvalidDriftFindingException"
Cohesion: 0.27
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 15 - "SEInvalidRenderedFileException"
Cohesion: 0.27
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 16 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 17 - "SEInvalidPackOwnershipException"
Cohesion: 0.32
Nodes (3): SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

## Knowledge Gaps
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ManagedFile` connect `ManagedFile` to `Manifest`, `pydantic`?**
  _High betweenness centrality (0.152) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `DriftFinding` (e.g. with `DriftState` and `DriftReport`) actually correct?**
  _`DriftFinding` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Manifest` be split into smaller, more focused modules?**
  _Cohesion score 0.09359605911330049 - nodes in this community are weakly interconnected._
- **Should `DriftFinding` be split into smaller, more focused modules?**
  _Cohesion score 0.0960591133004926 - nodes in this community are weakly interconnected._
- **Should `pydantic` be split into smaller, more focused modules?**
  _Cohesion score 0.10052910052910052 - nodes in this community are weakly interconnected._
- **Should `SEInvalidManagedFileException` be split into smaller, more focused modules?**
  _Cohesion score 0.13157894736842105 - nodes in this community are weakly interconnected._
- **Should `hscaffold_exceptions` be split into smaller, more focused modules?**
  _Cohesion score 0.14705882352941177 - nodes in this community are weakly interconnected._