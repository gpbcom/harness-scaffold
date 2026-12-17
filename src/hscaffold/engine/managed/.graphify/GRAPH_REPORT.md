# Graph Report - managed

## Corpus Check
- 37 files · ~13,501 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 484 nodes · 740 edges · 36 communities (6 shown, 30 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- OverrideFolder
- SafetyScan
- SettingsFile
- ThreeWayMerge
- Generation
- hscaffold_core_exception
- ManifestFile
- TemplateRenderer
- ToolFolder
- PackClaim
- MergeBaseFolder
- DriftCheck
- GitIgnoreFile
- generation_errors.py
- SEManifestFileError
- SESettingsFileError
- SEMergeError
- patterns

## God Nodes (most connected - your core abstractions)
1. `OverrideFolder` - 26 edges
2. `SafetyScan` - 19 edges
3. `SettingsFile` - 17 edges
4. `Generation` - 15 edges
5. `ThreeWayMerge` - 13 edges
6. `ManifestFile` - 12 edges
7. `TemplateRenderer` - 9 edges
8. `PackClaim` - 9 edges
9. `MergeBaseFolder` - 9 edges
10. `ToolFolder` - 8 edges

## Surprising Connections (you probably didn't know these)
- `Generation` --uses--> `ManifestFile`  [INFERRED]
  generation/generation.py → file/manifest/manifest.py
- `PackClaim` --uses--> `Generation`  [INFERRED]
  generation/claim/claim.py → generation/generation.py
- `Generation` --uses--> `SafetyScan`  [INFERRED]
  generation/generation.py → generation/scan/scan.py

## Import Cycles
- None detected.

## Communities (36 total, 30 thin omitted)

### Community 6 - "hscaffold_core_exception"
Cohesion: 0.10
Nodes (9): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing, SEScanPatternFileError, SEScanPatternFileUnparsable, SEScanPatternFileUnreadable, SEOverrideError (+1 more)

### Community 14 - "generation_errors.py"
Cohesion: 0.21
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 15 - "SEManifestFileError"
Cohesion: 0.23
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 16 - "SESettingsFileError"
Cohesion: 0.27
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 17 - "SEMergeError"
Cohesion: 0.27
Nodes (4): SEMergeBaseUnreadable, SEMergeBaseUnwritable, SEMergeChoicesInvalid, SEMergeError

### Community 18 - "patterns"
Cohesion: 0.33
Nodes (5): patterns, kind, name, pattern, what

## Knowledge Gaps
- **30 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `OverrideFolder` connect `OverrideFolder` to `scan.py`?**
  _High betweenness centrality (0.195) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Generation` (e.g. with `PackClaim` and `ManifestFile`) actually correct?**
  _`Generation` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `scan.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05888376856118792 - nodes in this community are weakly interconnected._
- **Why does `SafetyScan` connect `SafetyScan` to `scan.py`, `Generation`?**
  _High betweenness centrality (0.157) - this node is a cross-community bridge._
- **Should `OverrideFolder` be split into smaller, more focused modules?**
  _Cohesion score 0.06203007518796992 - nodes in this community are weakly interconnected._
- **Why does `SettingsFile` connect `SettingsFile` to `scan.py`?**
  _High betweenness centrality (0.132) - this node is a cross-community bridge._
- **Should `SafetyScan` be split into smaller, more focused modules?**
  _Cohesion score 0.08461538461538462 - nodes in this community are weakly interconnected._