# Graph Report - managed

## Corpus Check
- 34 files · ~9,437 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 370 nodes · 563 edges · 30 communities (3 shown, 27 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- OverrideMerge
- SEManifestFileError
- ContentDigest
- Generation
- TextFile
- ManifestFile
- OverrideFolder
- SettingsFile
- TemplateRenderer
- ToolFolder
- SettingsMerge
- DriftReportPrinter
- SESettingsFileError
- SETemplateError

## God Nodes (most connected - your core abstractions)
1. `OverrideMerge` - 19 edges
2. `SettingsFile` - 14 edges
3. `Generation` - 13 edges
4. `ManifestFile` - 12 edges
5. `TextFile` - 12 edges
6. `ContentDigest` - 11 edges
7. `OverrideFolder` - 11 edges
8. `SettingsMerge` - 11 edges
9. `TemplateRenderer` - 9 edges
10. `GitIgnoreFile` - 8 edges

## Surprising Connections (you probably didn't know these)
- `Generation` --uses--> `ContentDigest`  [INFERRED]
  generations/generation.py → digests/digest.py
- `SettingsFile` --uses--> `ContentDigest`  [INFERRED]
  settings/settings_file.py → digests/digest.py
- `Generation` --uses--> `ManifestFile`  [INFERRED]
  generations/generation.py → manifests/manifest_file.py
- `SettingsFile` --uses--> `TextFile`  [INFERRED]
  settings/settings_file.py → texts/text_file.py
- `TemplateRenderer` --uses--> `TextFile`  [INFERRED]
  templates/template.py → texts/text_file.py

## Import Cycles
- None detected.

## Communities (30 total, 27 thin omitted)

### Community 2 - "SEManifestFileError"
Cohesion: 0.08
Nodes (12): SEGenerationError, SEGenerationFileUnwritable, SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable, SETextFileError (+4 more)

### Community 13 - "SESettingsFileError"
Cohesion: 0.27
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 14 - "SETemplateError"
Cohesion: 0.27
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

## Knowledge Gaps
- **27 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `OverrideMerge` connect `OverrideMerge` to `logging`, `OverrideFolder`?**
  _High betweenness centrality (0.268) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `SettingsFile` (e.g. with `ContentDigest` and `SettingsMerge`) actually correct?**
  _`SettingsFile` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `logging` be split into smaller, more focused modules?**
  _Cohesion score 0.0851063829787234 - nodes in this community are weakly interconnected._
- **Why does `SEOverrideInvalid` connect `SEManifestFileError` to `OverrideMerge`, `OverrideFolder`?**
  _High betweenness centrality (0.228) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Generation` (e.g. with `ContentDigest` and `ManifestFile`) actually correct?**
  _`Generation` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `OverrideMerge` be split into smaller, more focused modules?**
  _Cohesion score 0.10158730158730159 - nodes in this community are weakly interconnected._
- **Why does `OverrideFolder` connect `OverrideFolder` to `logging`, `OverrideMerge`?**
  _High betweenness centrality (0.169) - this node is a cross-community bridge._