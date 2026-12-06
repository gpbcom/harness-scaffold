# Graph Report - managed

## Corpus Check
- 22 files · ~5,619 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 237 nodes · 352 edges · 21 communities (3 shown, 18 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- OverrideMerge
- Generation
- ManifestFile
- OverrideFolder
- SETextFileError
- TemplateRenderer
- SEManifestFileError
- TextFile
- SETemplateError
- ContentDigest

## God Nodes (most connected - your core abstractions)
1. `OverrideMerge` - 19 edges
2. `Generation` - 13 edges
3. `ManifestFile` - 12 edges
4. `OverrideFolder` - 11 edges
5. `TemplateRenderer` - 9 edges
6. `TextFile` - 8 edges
7. `SEManifestFileError` - 7 edges
8. `SETemplateError` - 6 edges
9. `ContentDigest` - 5 edges
10. `SETextFileError` - 5 edges

## Surprising Connections (you probably didn't know these)
- `Generation` --uses--> `ContentDigest`  [INFERRED]
  generations/generation.py → digests/digest.py
- `Generation` --uses--> `ManifestFile`  [INFERRED]
  generations/generation.py → manifests/manifest_file.py
- `TemplateRenderer` --uses--> `TextFile`  [INFERRED]
  templates/template_renderer.py → texts/text_file.py
- `OverrideFolder` --uses--> `OverrideMerge`  [INFERRED]
  overrides/override_folder.py → overrides/merges/override_merge.py

## Import Cycles
- None detected.

## Communities (21 total, 18 thin omitted)

### Community 5 - "SETextFileError"
Cohesion: 0.11
Nodes (7): SEGenerationError, SEGenerationFileUnwritable, SETextFileError, SETextFileUnreadable, SETextFileUnwritable, SEOverrideError, SEOverrideInvalid

### Community 7 - "SEManifestFileError"
Cohesion: 0.23
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 9 - "SETemplateError"
Cohesion: 0.27
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

## Knowledge Gaps
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `OverrideMerge` connect `OverrideMerge` to `generation.py`, `OverrideFolder`?**
  _High betweenness centrality (0.343) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Generation` (e.g. with `ContentDigest` and `ManifestFile`) actually correct?**
  _`Generation` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `OverrideMerge` be split into smaller, more focused modules?**
  _Cohesion score 0.10158730158730159 - nodes in this community are weakly interconnected._
- **Why does `SEOverrideInvalid` connect `SETextFileError` to `OverrideMerge`, `OverrideFolder`?**
  _High betweenness centrality (0.273) - this node is a cross-community bridge._
- **Should `generation.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0944741532976827 - nodes in this community are weakly interconnected._
- **Why does `OverrideFolder` connect `OverrideFolder` to `OverrideMerge`, `generation.py`?**
  _High betweenness centrality (0.212) - this node is a cross-community bridge._
- **Should `Generation` be split into smaller, more focused modules?**
  _Cohesion score 0.1476923076923077 - nodes in this community are weakly interconnected._