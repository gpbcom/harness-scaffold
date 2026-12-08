# Graph Report - managed

## Corpus Check
- 36 files · ~10,252 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 399 nodes · 611 edges · 33 communities (4 shown, 29 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- OverrideMerge
- ContentDigest
- Generation
- TextFile
- SETemplateError
- ManifestFile
- OverrideFolder
- SettingsFile
- TemplateRenderer
- ToolFolder
- PackClaim
- SettingsMerge
- generation_errors.py
- SEManifestFileError
- DriftReportPrinter
- SESettingsFileError

## God Nodes (most connected - your core abstractions)
1. `OverrideMerge` - 19 edges
2. `Generation` - 15 edges
3. `SettingsFile` - 14 edges
4. `ManifestFile` - 12 edges
5. `TextFile` - 12 edges
6. `ContentDigest` - 11 edges
7. `OverrideFolder` - 11 edges
8. `SettingsMerge` - 11 edges
9. `PackClaim` - 9 edges
10. `TemplateRenderer` - 9 edges

## Surprising Connections (you probably didn't know these)
- `Generation` --uses--> `ContentDigest`  [INFERRED]
  generations/generation.py → digests/digest.py
- `SettingsFile` --uses--> `ContentDigest`  [INFERRED]
  settings/settings_file.py → digests/digest.py
- `Generation` --uses--> `ManifestFile`  [INFERRED]
  generations/generation.py → manifests/manifest_file.py
- `PackClaim` --uses--> `Generation`  [INFERRED]
  pack_claims/pack_claim.py → generations/generation.py
- `SettingsFile` --uses--> `TextFile`  [INFERRED]
  settings/settings_file.py → texts/text_file.py

## Import Cycles
- None detected.

## Communities (33 total, 29 thin omitted)

### Community 5 - "SETemplateError"
Cohesion: 0.10
Nodes (9): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing, SETextFileError, SETextFileUnreadable, SETextFileUnwritable, SEOverrideError (+1 more)

### Community 13 - "generation_errors.py"
Cohesion: 0.21
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 14 - "SEManifestFileError"
Cohesion: 0.23
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 16 - "SESettingsFileError"
Cohesion: 0.27
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

## Knowledge Gaps
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Generation` connect `Generation` to `typing`, `ContentDigest`, `PackClaim`, `ManifestFile`?**
  _High betweenness centrality (0.165) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Generation` (e.g. with `ContentDigest` and `ManifestFile`) actually correct?**
  _`Generation` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.08078431372549019 - nodes in this community are weakly interconnected._
- **Why does `OverrideMerge` connect `OverrideMerge` to `typing`, `OverrideFolder`?**
  _High betweenness centrality (0.158) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `SettingsFile` (e.g. with `ContentDigest` and `SettingsMerge`) actually correct?**
  _`SettingsFile` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `OverrideMerge` be split into smaller, more focused modules?**
  _Cohesion score 0.10158730158730159 - nodes in this community are weakly interconnected._
- **Why does `ContentDigest` connect `ContentDigest` to `typing`, `SettingsFile`, `Generation`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._