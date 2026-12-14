# Graph Report - managed

## Corpus Check
- 69 files · ~9,183 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 515 nodes · 667 edges · 59 communities (15 shown, 44 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- MergeHunk
- SafetyScanAnswer
- Manifest
- DriftFinding
- hscaffold_exception
- SEInvalidManagedFileException
- ManagedFile
- Override
- PackOwnership
- SafetyScanFinding
- SEInvalidManifestException
- OverrideReport
- SafetyScanPattern
- SEInvalidFileMergeException
- SEInvalidMergeHunkException
- RenderedFile
- SEInvalidOverrideReportException
- Template
- SEInvalidSafetyScanPatternException
- SEInvalidDriftFindingException
- SEInvalidOverrideException
- SEInvalidRenderedFileException
- SEInvalidTemplateException
- SEInvalidSafetyScanQuestionException

## God Nodes (most connected - your core abstractions)
1. `MergeHunk` - 15 edges
2. `FileMerge` - 13 edges
3. `Manifest` - 12 edges
4. `ManagedFile` - 11 edges
5. `DriftFinding` - 10 edges
6. `SafetyScanFinding` - 10 edges
7. `SEInvalidManagedFileException` - 9 edges
8. `SEInvalidManifestException` - 9 edges
9. `PackOwnership` - 9 edges
10. `DriftReport` - 8 edges

## Surprising Connections (you probably didn't know these)
- `ManifestEntry` --inherits--> `ManagedFile`  [EXTRACTED]
  manifest/entry/entry.py → file/file.py
- `SEInvalidManifestEntryException` --inherits--> `SEInvalidManagedFileException`  [EXTRACTED]
  manifest/entry/exception/manifest_entry_exceptions.py → file/exception/managed_file_exceptions.py
- `DriftFinding` --uses--> `DriftState`  [INFERRED]
  drift/finding/finding.py → drift/finding/enums.py
- `DriftReport` --uses--> `DriftState`  [INFERRED]
  drift/report/report.py → drift/finding/enums.py
- `DriftReport` --uses--> `DriftFinding`  [INFERRED]
  drift/report/report.py → drift/finding/finding.py

## Import Cycles
- None detected.

## Communities (59 total, 44 thin omitted)

### Community 2 - "SafetyScanAnswer"
Cohesion: 0.08
Nodes (6): ManagedFileKind, MergeHunkKind, OverlapChoice, SafetyScanAnswer, SafetyScanKind, SafetyScanQuestion

### Community 4 - "DriftFinding"
Cohesion: 0.10
Nodes (3): DriftState, DriftFinding, DriftReport

### Community 5 - "hscaffold_exception"
Cohesion: 0.09
Nodes (11): SEDriftReportInvalidFindings, SEInvalidDriftReportException, SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack, SEInvalidSafetyScanFindingException, SESafetyScanFindingInvalidCheck, SESafetyScanFindingInvalidKind (+3 more)

### Community 6 - "SEInvalidManagedFileException"
Cohesion: 0.13
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 8 - "Override"
Cohesion: 0.15
Nodes (3): OverrideFormat, OverrideMode, Override

### Community 11 - "SEInvalidManifestException"
Cohesion: 0.17
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 14 - "SEInvalidFileMergeException"
Cohesion: 0.20
Nodes (6): SEFileMergeInvalidBaseText, SEFileMergeInvalidEngineText, SEFileMergeInvalidHunks, SEFileMergeInvalidPath, SEFileMergeInvalidTeamText, SEInvalidFileMergeException

### Community 15 - "SEInvalidMergeHunkException"
Cohesion: 0.20
Nodes (6): SEInvalidMergeHunkException, SEMergeHunkInvalidBaseLines, SEMergeHunkInvalidEngineLines, SEMergeHunkInvalidKind, SEMergeHunkInvalidStartLine, SEMergeHunkInvalidTeamLines

### Community 17 - "SEInvalidOverrideReportException"
Cohesion: 0.23
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 19 - "SEInvalidSafetyScanPatternException"
Cohesion: 0.23
Nodes (5): SEInvalidSafetyScanPatternException, SESafetyScanPatternInvalidKind, SESafetyScanPatternInvalidName, SESafetyScanPatternInvalidPattern, SESafetyScanPatternInvalidWhat

### Community 20 - "SEInvalidDriftFindingException"
Cohesion: 0.27
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 21 - "SEInvalidOverrideException"
Cohesion: 0.27
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 22 - "SEInvalidRenderedFileException"
Cohesion: 0.27
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 23 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 24 - "SEInvalidSafetyScanQuestionException"
Cohesion: 0.32
Nodes (3): SEInvalidSafetyScanQuestionException, SESafetyScanQuestionInvalidFinding, SESafetyScanQuestionInvalidOptions

## Knowledge Gaps
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ManagedFile` connect `ManagedFile` to `pydantic`, `Manifest`?**
  _High betweenness centrality (0.095) - this node is a cross-community bridge._
- **Should `pydantic` be split into smaller, more focused modules?**
  _Cohesion score 0.07317073170731707 - nodes in this community are weakly interconnected._
- **Should `MergeHunk` be split into smaller, more focused modules?**
  _Cohesion score 0.07084785133565621 - nodes in this community are weakly interconnected._
- **Should `SafetyScanAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.07661290322580645 - nodes in this community are weakly interconnected._
- **Should `Manifest` be split into smaller, more focused modules?**
  _Cohesion score 0.09359605911330049 - nodes in this community are weakly interconnected._
- **Should `DriftFinding` be split into smaller, more focused modules?**
  _Cohesion score 0.0960591133004926 - nodes in this community are weakly interconnected._
- **Should `hscaffold_exception` be split into smaller, more focused modules?**
  _Cohesion score 0.08866995073891626 - nodes in this community are weakly interconnected._