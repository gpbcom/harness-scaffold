# Graph Report - managed

## Corpus Check
- 57 files · ~7,578 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 423 nodes · 545 edges · 49 communities (13 shown, 36 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Manifest
- DriftFinding
- SafetyScanQuestion
- hscaffold_exceptions
- SEInvalidManagedFileException
- ManagedFile
- Override
- PackOwnership
- SafetyScanFinding
- SEInvalidManifestException
- OverrideReport
- SafetyScanPattern
- SEInvalidSafetyScanFindingException
- RenderedFile
- SEInvalidOverrideReportException
- Template
- SEInvalidSafetyScanPatternException
- SEInvalidDriftFindingException
- SEInvalidOverrideException
- SEInvalidTemplateException
- SEInvalidSafetyScanQuestionException

## God Nodes (most connected - your core abstractions)
1. `Manifest` - 12 edges
2. `ManagedFile` - 11 edges
3. `SafetyScanFinding` - 11 edges
4. `DriftFinding` - 10 edges
5. `SEInvalidManagedFileException` - 9 edges
6. `SEInvalidManifestException` - 9 edges
7. `PackOwnership` - 9 edges
8. `DriftReport` - 8 edges
9. `OverrideReport` - 8 edges
10. `SEInvalidSafetyScanFindingException` - 8 edges

## Surprising Connections (you probably didn't know these)
- `ManifestEntry` --inherits--> `ManagedFile`  [EXTRACTED]
  manifests/entries/manifest_entry.py → managed_files/managed_file.py
- `SEInvalidManifestEntryException` --inherits--> `SEInvalidManagedFileException`  [EXTRACTED]
  manifests/entries/exceptions/manifest_entry_exceptions.py → managed_files/exceptions/managed_file_exceptions.py
- `SafetyScanQuestion` --uses--> `SafetyScanFinding`  [INFERRED]
  safety_scans/questions/safety_scan_question.py → safety_scans/findings/safety_scan_finding.py
- `DriftFinding` --uses--> `DriftState`  [INFERRED]
  drift/findings/drift_finding.py → drift/findings/enums.py
- `DriftReport` --uses--> `DriftFinding`  [INFERRED]
  drift/reports/drift_report.py → drift/findings/drift_finding.py

## Import Cycles
- None detected.

## Communities (49 total, 36 thin omitted)

### Community 2 - "DriftFinding"
Cohesion: 0.10
Nodes (3): DriftFinding, DriftState, DriftReport

### Community 3 - "SafetyScanQuestion"
Cohesion: 0.10
Nodes (4): ManagedFileKind, SafetyScanAnswer, SafetyScanKind, SafetyScanQuestion

### Community 4 - "hscaffold_exceptions"
Cohesion: 0.10
Nodes (9): SEDriftReportInvalidFindings, SEInvalidDriftReportException, SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack, SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion (+1 more)

### Community 5 - "SEInvalidManagedFileException"
Cohesion: 0.13
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 7 - "Override"
Cohesion: 0.15
Nodes (3): OverrideFormat, OverrideMode, Override

### Community 10 - "SEInvalidManifestException"
Cohesion: 0.17
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 13 - "SEInvalidSafetyScanFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidSafetyScanFindingException, SESafetyScanFindingInvalidCheck, SESafetyScanFindingInvalidKind, SESafetyScanFindingInvalidLine, SESafetyScanFindingInvalidPath, SESafetyScanFindingInvalidWhat

### Community 15 - "SEInvalidOverrideReportException"
Cohesion: 0.23
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 17 - "SEInvalidSafetyScanPatternException"
Cohesion: 0.23
Nodes (5): SEInvalidSafetyScanPatternException, SESafetyScanPatternInvalidKind, SESafetyScanPatternInvalidName, SESafetyScanPatternInvalidPattern, SESafetyScanPatternInvalidWhat

### Community 18 - "SEInvalidDriftFindingException"
Cohesion: 0.27
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 19 - "SEInvalidOverrideException"
Cohesion: 0.27
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 20 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 21 - "SEInvalidSafetyScanQuestionException"
Cohesion: 0.32
Nodes (3): SEInvalidSafetyScanQuestionException, SESafetyScanQuestionInvalidFinding, SESafetyScanQuestionInvalidOptions

## Knowledge Gaps
- **36 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ManagedFile` connect `ManagedFile` to `pydantic`, `Manifest`?**
  _High betweenness centrality (0.115) - this node is a cross-community bridge._
- **Should `pydantic` be split into smaller, more focused modules?**
  _Cohesion score 0.08412698412698413 - nodes in this community are weakly interconnected._
- **Should `Manifest` be split into smaller, more focused modules?**
  _Cohesion score 0.09359605911330049 - nodes in this community are weakly interconnected._
- **Should `DriftFinding` be split into smaller, more focused modules?**
  _Cohesion score 0.0960591133004926 - nodes in this community are weakly interconnected._
- **Should `SafetyScanQuestion` be split into smaller, more focused modules?**
  _Cohesion score 0.09666666666666666 - nodes in this community are weakly interconnected._
- **Should `hscaffold_exceptions` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Should `SEInvalidManagedFileException` be split into smaller, more focused modules?**
  _Cohesion score 0.13157894736842105 - nodes in this community are weakly interconnected._