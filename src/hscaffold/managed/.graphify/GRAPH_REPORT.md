# Graph Report - managed

## Corpus Check
- 47 files · ~12,765 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 496 nodes · 747 edges · 40 communities (7 shown, 33 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- typing
- ScanReview
- OverrideMerge
- ContentDigest
- Generation
- TextFile
- ScanPatternFile
- hscaffold_exception
- review.py
- ManifestFile
- OverrideFolder
- SettingsFile
- TemplateRenderer
- ToolFolder
- PackClaim
- SettingsMerge
- SEManifestFileError
- SESettingsFileError
- patterns

## God Nodes (most connected - your core abstractions)
1. `OverrideMerge` - 19 edges
2. `Generation` - 15 edges
3. `SettingsFile` - 12 edges
4. `ContentDigest` - 11 edges
5. `ManifestFile` - 11 edges
6. `OverrideFolder` - 11 edges
7. `ScanReview` - 11 edges
8. `SettingsMerge` - 10 edges
9. `PackClaim` - 9 edges
10. `ScanPatternFile` - 9 edges

## Surprising Connections (you probably didn't know these)
- `Generation` --uses--> `ContentDigest`  [INFERRED]
  generation/generation.py → digest/digest.py
- `SettingsFile` --uses--> `ContentDigest`  [INFERRED]
  settings/file.py → digest/digest.py
- `Generation` --uses--> `ScanReview`  [INFERRED]
  generation/generation.py → scan/review.py
- `PackClaim` --uses--> `Generation`  [INFERRED]
  pack/claim/claim.py → generation/generation.py
- `DriftCheck` --uses--> `ContentDigest`  [INFERRED]
  drift/drift.py → digest/digest.py

## Import Cycles
- None detected.

## Communities (40 total, 33 thin omitted)

### Community 0 - "typing"
Cohesion: 0.06
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 1 - "ScanReview"
Cohesion: 0.06
Nodes (3): ScanQuestionView, ScanReview, SafetyScan

### Community 6 - "ScanPatternFile"
Cohesion: 0.12
Nodes (4): SEScanPatternFileError, SEScanPatternFileUnparsable, SEScanPatternFileUnreadable, ScanPatternFile

### Community 7 - "hscaffold_exception"
Cohesion: 0.10
Nodes (9): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing, SETextFileError, SETextFileUnreadable, SETextFileUnwritable, SEOverrideError (+1 more)

### Community 16 - "SEManifestFileError"
Cohesion: 0.23
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 17 - "SESettingsFileError"
Cohesion: 0.27
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 19 - "patterns"
Cohesion: 0.33
Nodes (5): patterns, kind, name, pattern, what

## Knowledge Gaps
- **33 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `OverrideMerge` connect `OverrideMerge` to `typing`, `OverrideFolder`?**
  _High betweenness centrality (0.127) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Generation` (e.g. with `ContentDigest` and `ScanReview`) actually correct?**
  _`Generation` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.056265984654731455 - nodes in this community are weakly interconnected._
- **Why does `Generation` connect `Generation` to `typing`, `ScanReview`, `ContentDigest`, `PackClaim`?**
  _High betweenness centrality (0.125) - this node is a cross-community bridge._
- **Should `ScanReview` be split into smaller, more focused modules?**
  _Cohesion score 0.0641025641025641 - nodes in this community are weakly interconnected._
- **Why does `ContentDigest` connect `ContentDigest` to `typing`, `SettingsFile`, `Generation`?**
  _High betweenness centrality (0.088) - this node is a cross-community bridge._
- **Should `OverrideMerge` be split into smaller, more focused modules?**
  _Cohesion score 0.10158730158730159 - nodes in this community are weakly interconnected._