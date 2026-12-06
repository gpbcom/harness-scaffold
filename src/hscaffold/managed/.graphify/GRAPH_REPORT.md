# Graph Report - managed

## Corpus Check
- 25 files · ~6,590 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 273 nodes · 399 edges · 23 communities (3 shown, 20 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `dfb751be`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- generation.py
- OverrideMerge
- Generation
- SEManifestFileError
- ContentDigest
- ManifestFile
- OverrideFolder
- TemplateRenderer
- SETemplateError
- DriftReportPrinter
- SETextFileError

## God Nodes (most connected - your core abstractions)
1. `OverrideMerge` - 19 edges
2. `Generation` - 13 edges
3. `ManifestFile` - 12 edges
4. `OverrideFolder` - 11 edges
5. `ContentDigest` - 9 edges
6. `TemplateRenderer` - 9 edges
7. `TextFile` - 8 edges
8. `SEManifestFileError` - 7 edges
9. `DriftCheck` - 6 edges
10. `SETemplateError` - 6 edges

## Surprising Connections (you probably didn't know these)
- `Generation` --uses--> `ContentDigest`  [INFERRED]
  generations/generation.py → digests/digest.py
- `Generation` --uses--> `ManifestFile`  [INFERRED]
  generations/generation.py → manifests/manifest_file.py
- `TemplateRenderer` --uses--> `TextFile`  [INFERRED]
  templates/template_renderer.py → texts/text_file.py
- `DriftCheck` --uses--> `ContentDigest`  [INFERRED]
  drift/drift_check.py → digests/digest.py
- `OverrideFolder` --uses--> `OverrideMerge`  [INFERRED]
  overrides/override_folder.py → overrides/merges/override_merge.py

## Import Cycles
- None detected.

## Communities (23 total, 20 thin omitted)

### Community 3 - "SEManifestFileError"
Cohesion: 0.10
Nodes (9): SEGenerationError, SEGenerationFileUnwritable, SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable, SEOverrideError (+1 more)

### Community 8 - "SETemplateError"
Cohesion: 0.27
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 10 - "SETextFileError"
Cohesion: 0.32
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

## Knowledge Gaps
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `OverrideMerge` connect `OverrideMerge` to `generation.py`, `OverrideFolder`?**
  _High betweenness centrality (0.313) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Generation` (e.g. with `ContentDigest` and `ManifestFile`) actually correct?**
  _`Generation` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `generation.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07053140096618357 - nodes in this community are weakly interconnected._
- **Why does `SEOverrideInvalid` connect `SEManifestFileError` to `OverrideMerge`, `OverrideFolder`?**
  _High betweenness centrality (0.245) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `ContentDigest` (e.g. with `DriftCheck` and `Generation`) actually correct?**
  _`ContentDigest` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `OverrideMerge` be split into smaller, more focused modules?**
  _Cohesion score 0.10158730158730159 - nodes in this community are weakly interconnected._
- **Why does `OverrideFolder` connect `OverrideFolder` to `generation.py`, `OverrideMerge`?**
  _High betweenness centrality (0.198) - this node is a cross-community bridge._