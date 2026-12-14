# Graph Report - managed

## Corpus Check
- 55 files · ~14,990 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 569 nodes · 845 edges · 49 communities (8 shown, 41 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- OverrideMerge
- ScanReview
- SettingsFile
- ThreeWayMerge
- OverrideFolder
- hscaffold_exception
- Generation
- TextFile
- ManifestFile
- TemplateRenderer
- ToolFolder
- PackClaim
- ScanPatternFile
- SettingsMerge
- MergeBaseFolder
- generation_errors.py
- DriftCheck
- SEManifestFileError
- DriftReportPrinter
- SETemplateError
- SEMergeError
- patterns

## God Nodes (most connected - your core abstractions)
1. `OverrideMerge` - 21 edges
2. `Generation` - 15 edges
3. `ThreeWayMerge` - 13 edges
4. `SettingsFile` - 12 edges
5. `ContentDigest` - 11 edges
6. `ManifestFile` - 11 edges
7. `OverrideFolder` - 11 edges
8. `ScanReview` - 11 edges
9. `SettingsMerge` - 10 edges
10. `PackClaim` - 9 edges

## Surprising Connections (you probably didn't know these)
- `DriftCheck` --uses--> `ContentDigest`  [INFERRED]
  drift/drift.py → digest/digest.py
- `Generation` --uses--> `ContentDigest`  [INFERRED]
  generation/generation.py → digest/digest.py
- `Generation` --uses--> `ScanReview`  [INFERRED]
  generation/generation.py → scan/review.py
- `PackClaim` --uses--> `Generation`  [INFERRED]
  pack/claim/claim.py → generation/generation.py
- `SettingsFile` --uses--> `ContentDigest`  [INFERRED]
  settings/file.py → digest/digest.py

## Import Cycles
- None detected.

## Communities (49 total, 41 thin omitted)

### Community 2 - "ScanReview"
Cohesion: 0.06
Nodes (3): ScanQuestionView, ScanReview, SafetyScan

### Community 5 - "OverrideFolder"
Cohesion: 0.10
Nodes (3): SEOverrideError, SEOverrideInvalid, OverrideFolder

### Community 6 - "hscaffold_exception"
Cohesion: 0.09
Nodes (10): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable, SETextFileError, SETextFileUnreadable, SETextFileUnwritable, SEScanPatternFileError (+2 more)

### Community 16 - "generation_errors.py"
Cohesion: 0.21
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 18 - "SEManifestFileError"
Cohesion: 0.23
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 20 - "SETemplateError"
Cohesion: 0.27
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 21 - "SEMergeError"
Cohesion: 0.27
Nodes (4): SEMergeBaseUnreadable, SEMergeBaseUnwritable, SEMergeChoicesInvalid, SEMergeError

### Community 23 - "patterns"
Cohesion: 0.33
Nodes (5): patterns, kind, name, pattern, what

## Knowledge Gaps
- **41 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `OverrideMerge` connect `OverrideMerge` to `typing`, `OverrideFolder`?**
  _High betweenness centrality (0.123) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Generation` (e.g. with `ContentDigest` and `ScanReview`) actually correct?**
  _`Generation` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.052289815447710185 - nodes in this community are weakly interconnected._
- **Why does `Generation` connect `Generation` to `typing`, `ScanReview`, `SettingsFile`, `PackClaim`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Should `OverrideMerge` be split into smaller, more focused modules?**
  _Cohesion score 0.09102564102564102 - nodes in this community are weakly interconnected._
- **Why does `ThreeWayMerge` connect `ThreeWayMerge` to `typing`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._
- **Should `ScanReview` be split into smaller, more focused modules?**
  _Cohesion score 0.0641025641025641 - nodes in this community are weakly interconnected._