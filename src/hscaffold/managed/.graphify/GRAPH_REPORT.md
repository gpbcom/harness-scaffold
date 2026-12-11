# Graph Report - managed

## Corpus Check
- 44 files · ~12,765 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 493 nodes · 754 edges · 39 communities (7 shown, 32 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 16 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ScanReview
- SettingsFile
- OverrideMerge
- Generation
- TextFile
- ManifestFile
- hscaffold_exceptions
- OverrideFolder
- TemplateRenderer
- ToolFolder
- PackClaim
- ScanPatternFile
- SettingsMerge
- generation_errors.py
- DriftCheck
- SEManifestFileError
- DriftReportPrinter
- SESettingsFileError
- SETemplateError
- patterns

## God Nodes (most connected - your core abstractions)
1. `OverrideMerge` - 19 edges
2. `Generation` - 16 edges
3. `SettingsFile` - 14 edges
4. `TextFile` - 14 edges
5. `ManifestFile` - 12 edges
6. `ContentDigest` - 11 edges
7. `OverrideFolder` - 11 edges
8. `ScanReview` - 11 edges
9. `SettingsMerge` - 11 edges
10. `ScanPatternFile` - 10 edges

## Surprising Connections (you probably didn't know these)
- `DriftCheck` --uses--> `ContentDigest`  [INFERRED]
  drift/drift.py → digests/digest.py
- `Generation` --uses--> `ContentDigest`  [INFERRED]
  generations/generation.py → digests/digest.py
- `Generation` --uses--> `ManifestFile`  [INFERRED]
  generations/generation.py → manifests/manifest_file.py
- `Generation` --uses--> `ScanReview`  [INFERRED]
  generations/generation.py → scans/scan_review.py
- `PackClaim` --uses--> `Generation`  [INFERRED]
  pack_claims/pack_claim.py → generations/generation.py

## Import Cycles
- None detected.

## Communities (39 total, 32 thin omitted)

### Community 1 - "ScanReview"
Cohesion: 0.06
Nodes (3): ScanQuestionView, ScanReview, SafetyScan

### Community 7 - "hscaffold_exceptions"
Cohesion: 0.11
Nodes (8): SETextFileError, SETextFileUnreadable, SETextFileUnwritable, SEOverrideError, SEOverrideInvalid, SEScanPatternFileError, SEScanPatternFileUnparsable, SEScanPatternFileUnreadable

### Community 14 - "generation_errors.py"
Cohesion: 0.21
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 16 - "SEManifestFileError"
Cohesion: 0.23
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 18 - "SESettingsFileError"
Cohesion: 0.27
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 19 - "SETemplateError"
Cohesion: 0.27
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 21 - "patterns"
Cohesion: 0.33
Nodes (5): patterns, kind, name, pattern, what

## Knowledge Gaps
- **32 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Generation` connect `Generation` to `typing`, `ScanReview`, `SettingsFile`, `ManifestFile`, `PackClaim`?**
  _High betweenness centrality (0.146) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Generation` (e.g. with `ContentDigest` and `ManifestFile`) actually correct?**
  _`Generation` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.05879917184265011 - nodes in this community are weakly interconnected._
- **Why does `OverrideMerge` connect `OverrideMerge` to `typing`, `OverrideFolder`?**
  _High betweenness centrality (0.129) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `SettingsFile` (e.g. with `ContentDigest` and `SettingsMerge`) actually correct?**
  _`SettingsFile` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `ScanReview` be split into smaller, more focused modules?**
  _Cohesion score 0.0641025641025641 - nodes in this community are weakly interconnected._
- **Why does `TextFile` connect `TextFile` to `typing`, `ScanReview`, `SettingsFile`, `TemplateRenderer`, `ScanPatternFile`?**
  _High betweenness centrality (0.117) - this node is a cross-community bridge._