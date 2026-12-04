# Graph Report - managed

## Corpus Check
- 16 files · ~3,444 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 160 nodes · 227 edges · 16 communities (3 shown, 13 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Generation
- ManifestFile
- TemplateRenderer
- SETextFileError
- SEManifestFileError
- TextFile
- SETemplateError
- ContentDigest

## God Nodes (most connected - your core abstractions)
1. `Generation` - 13 edges
2. `ManifestFile` - 12 edges
3. `TemplateRenderer` - 9 edges
4. `TextFile` - 8 edges
5. `SEManifestFileError` - 7 edges
6. `SETemplateError` - 6 edges
7. `ContentDigest` - 5 edges
8. `SETextFileError` - 5 edges
9. `SEGenerationError` - 4 edges
10. `SEGenerationFileUnwritable` - 3 edges

## Surprising Connections (you probably didn't know these)
- `Generation` --uses--> `ContentDigest`  [INFERRED]
  generations/generation.py → digests/digest.py
- `Generation` --uses--> `ManifestFile`  [INFERRED]
  generations/generation.py → manifests/manifest_file.py
- `TemplateRenderer` --uses--> `TextFile`  [INFERRED]
  templates/template_renderer.py → texts/text_file.py

## Import Cycles
- None detected.

## Communities (16 total, 13 thin omitted)

### Community 4 - "SETextFileError"
Cohesion: 0.16
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 5 - "SEManifestFileError"
Cohesion: 0.23
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 7 - "SETemplateError"
Cohesion: 0.27
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

## Knowledge Gaps
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Generation` connect `Generation` to `ContentDigest`, `ManifestFile`, `generation.py`?**
  _High betweenness centrality (0.209) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Generation` (e.g. with `ContentDigest` and `ManifestFile`) actually correct?**
  _`Generation` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Generation` be split into smaller, more focused modules?**
  _Cohesion score 0.1476923076923077 - nodes in this community are weakly interconnected._
- **Why does `ManifestFile` connect `ManifestFile` to `Generation`, `generation.py`?**
  _High betweenness centrality (0.181) - this node is a cross-community bridge._
- **Should `ManifestFile` be split into smaller, more focused modules?**
  _Cohesion score 0.14130434782608695 - nodes in this community are weakly interconnected._
- **Why does `TemplateRenderer` connect `TemplateRenderer` to `generation.py`, `TextFile`?**
  _High betweenness centrality (0.139) - this node is a cross-community bridge._
- **Should `generation.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13438735177865613 - nodes in this community are weakly interconnected._