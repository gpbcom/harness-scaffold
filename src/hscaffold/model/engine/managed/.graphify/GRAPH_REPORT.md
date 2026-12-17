# Graph Report - managed

## Corpus Check
- 64 files · ~8,641 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 483 nodes · 628 edges · 55 communities (14 shown, 41 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- MergeHunk
- DriftFinding
- hscaffold_core_exception
- SafetyScanAnswer
- ManagedFile
- Manifest
- SEInvalidManagedFileException
- Override
- PackOwnership
- SafetyScanFinding
- SEInvalidManifestException
- OverrideReport
- SafetyScanPattern
- SEInvalidMergeHunkException
- SEInvalidSafetyScanFindingException
- RenderedFile
- SEInvalidOverrideReportException
- SEInvalidSafetyScanPatternException
- SEInvalidDriftFindingException
- SEInvalidOverrideException
- SEInvalidRenderedFileException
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
- `SEInvalidManifestEntryException` --inherits--> `SEInvalidManagedFileException`  [EXTRACTED]
  manifest/entry/exception/manifest_entry_exceptions.py → file/exception/managed_file_exceptions.py
- `ManifestEntry` --inherits--> `ManagedFile`  [EXTRACTED]
  manifest/entry/entry.py → file/file.py
- `Manifest` --uses--> `ManifestEntry`  [INFERRED]
  manifest/manifest.py → manifest/entry/entry.py
- `DriftFinding` --uses--> `DriftState`  [INFERRED]
  drift/finding/finding.py → drift/finding/enums.py
- `DriftReport` --uses--> `DriftState`  [INFERRED]
  drift/report/report.py → drift/finding/enums.py

## Import Cycles
- None detected.

## Communities (55 total, 41 thin omitted)

### Community 2 - "DriftFinding"
Cohesion: 0.10
Nodes (3): DriftState, DriftFinding, DriftReport

### Community 3 - "hscaffold_core_exception"
Cohesion: 0.09
Nodes (11): SEDriftReportInvalidFindings, SEInvalidDriftReportException, SEFileMergeInvalidBaseText, SEFileMergeInvalidEngineText, SEFileMergeInvalidHunks, SEFileMergeInvalidPath, SEFileMergeInvalidTeamText, SEInvalidFileMergeException (+3 more)

### Community 4 - "SafetyScanAnswer"
Cohesion: 0.09
Nodes (5): MergeHunkKind, OverlapChoice, SafetyScanAnswer, SafetyScanKind, SafetyScanQuestion

### Community 7 - "SEInvalidManagedFileException"
Cohesion: 0.13
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 8 - "Override"
Cohesion: 0.15
Nodes (3): OverrideFormat, OverrideMode, Override

### Community 11 - "SEInvalidManifestException"
Cohesion: 0.17
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 14 - "SEInvalidMergeHunkException"
Cohesion: 0.20
Nodes (6): SEInvalidMergeHunkException, SEMergeHunkInvalidBaseLines, SEMergeHunkInvalidEngineLines, SEMergeHunkInvalidKind, SEMergeHunkInvalidStartLine, SEMergeHunkInvalidTeamLines

### Community 15 - "SEInvalidSafetyScanFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidSafetyScanFindingException, SESafetyScanFindingInvalidCheck, SESafetyScanFindingInvalidKind, SESafetyScanFindingInvalidLine, SESafetyScanFindingInvalidPath, SESafetyScanFindingInvalidWhat

### Community 17 - "SEInvalidOverrideReportException"
Cohesion: 0.23
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 18 - "SEInvalidSafetyScanPatternException"
Cohesion: 0.23
Nodes (5): SEInvalidSafetyScanPatternException, SESafetyScanPatternInvalidKind, SESafetyScanPatternInvalidName, SESafetyScanPatternInvalidPattern, SESafetyScanPatternInvalidWhat

### Community 19 - "SEInvalidDriftFindingException"
Cohesion: 0.27
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 20 - "SEInvalidOverrideException"
Cohesion: 0.27
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 21 - "SEInvalidRenderedFileException"
Cohesion: 0.27
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 22 - "SEInvalidSafetyScanQuestionException"
Cohesion: 0.32
Nodes (3): SEInvalidSafetyScanQuestionException, SESafetyScanQuestionInvalidFinding, SESafetyScanQuestionInvalidOptions

## Knowledge Gaps
- **41 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MergeHunk` connect `MergeHunk` to `pydantic`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._
- **Should `MergeHunk` be split into smaller, more focused modules?**
  _Cohesion score 0.07084785133565621 - nodes in this community are weakly interconnected._
- **Should `pydantic` be split into smaller, more focused modules?**
  _Cohesion score 0.0796221322537112 - nodes in this community are weakly interconnected._
- **Should `DriftFinding` be split into smaller, more focused modules?**
  _Cohesion score 0.0960591133004926 - nodes in this community are weakly interconnected._
- **Should `hscaffold_core_exception` be split into smaller, more focused modules?**
  _Cohesion score 0.08866995073891626 - nodes in this community are weakly interconnected._
- **Should `SafetyScanAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.09401709401709402 - nodes in this community are weakly interconnected._
- **Should `ManagedFile` be split into smaller, more focused modules?**
  _Cohesion score 0.12307692307692308 - nodes in this community are weakly interconnected._