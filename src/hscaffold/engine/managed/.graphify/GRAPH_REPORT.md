# Graph Report - managed

## Corpus Check
- 47 files · ~14,382 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 544 nodes · 812 edges · 43 communities (7 shown, 36 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ScanReview
- OverrideMerge
- generation_errors.py
- ThreeWayMerge
- OverrideFolder
- Generation
- ManifestFile
- SettingsMerge
- SettingsFile
- TemplateRenderer
- ToolFolder
- PackClaim
- ScanPatternFile
- MergeBaseFolder
- GitIgnoreFile
- DriftCheck
- SEManifestFileError
- DriftReportPrinter
- SETemplateError
- SEMergeError
- PlaceholderFile
- patterns

## God Nodes (most connected - your core abstractions)
1. `OverrideMerge` - 20 edges
2. `Generation` - 15 edges
3. `ThreeWayMerge` - 13 edges
4. `ManifestFile` - 12 edges
5. `SettingsFile` - 12 edges
6. `SettingsMerge` - 11 edges
7. `ScanReview` - 11 edges
8. `OverrideFolder` - 10 edges
9. `PackClaim` - 9 edges
10. `ScanPatternFile` - 9 edges

## Surprising Connections (you probably didn't know these)
- `Generation` --uses--> `ManifestFile`  [INFERRED]
  generation/generation.py → file/manifest/manifest.py
- `SettingsFile` --uses--> `SettingsMerge`  [INFERRED]
  file/settings/settings.py → file/settings/merge/merge.py
- `PackClaim` --uses--> `Generation`  [INFERRED]
  generation/claim/claim.py → generation/generation.py
- `Generation` --uses--> `ScanReview`  [INFERRED]
  generation/generation.py → generation/scan/review.py
- `SafetyScan` --uses--> `ScanPatternFile`  [INFERRED]
  generation/scan/scan.py → generation/scan/pattern_file.py

## Import Cycles
- None detected.

## Communities (43 total, 36 thin omitted)

### Community 1 - "ScanReview"
Cohesion: 0.06
Nodes (3): ScanQuestionView, ScanReview, SafetyScan

### Community 3 - "generation_errors.py"
Cohesion: 0.08
Nodes (12): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders, SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable (+4 more)

### Community 5 - "OverrideFolder"
Cohesion: 0.10
Nodes (3): SEOverrideError, SEOverrideInvalid, OverrideFolder

### Community 17 - "SEManifestFileError"
Cohesion: 0.23
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 19 - "SETemplateError"
Cohesion: 0.27
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 20 - "SEMergeError"
Cohesion: 0.27
Nodes (4): SEMergeBaseUnreadable, SEMergeBaseUnwritable, SEMergeChoicesInvalid, SEMergeError

### Community 22 - "patterns"
Cohesion: 0.33
Nodes (5): patterns, kind, name, pattern, what

## Knowledge Gaps
- **36 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `OverrideMerge` connect `OverrideMerge` to `typing`, `OverrideFolder`?**
  _High betweenness centrality (0.130) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Generation` (e.g. with `PackClaim` and `ManifestFile`) actually correct?**
  _`Generation` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.05194805194805195 - nodes in this community are weakly interconnected._
- **Why does `Generation` connect `Generation` to `typing`, `ScanReview`, `PackClaim`, `ManifestFile`?**
  _High betweenness centrality (0.103) - this node is a cross-community bridge._
- **Should `ScanReview` be split into smaller, more focused modules?**
  _Cohesion score 0.0641025641025641 - nodes in this community are weakly interconnected._
- **Why does `ThreeWayMerge` connect `ThreeWayMerge` to `typing`?**
  _High betweenness centrality (0.090) - this node is a cross-community bridge._
- **Should `OverrideMerge` be split into smaller, more focused modules?**
  _Cohesion score 0.09102564102564102 - nodes in this community are weakly interconnected._