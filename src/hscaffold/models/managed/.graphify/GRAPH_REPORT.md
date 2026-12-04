# Graph Report - managed

## Corpus Check
- 9 files · ~770 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 58 nodes · 65 edges · 10 communities (2 shown, 8 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Template
- SEInvalidRenderedFileException
- RenderedFile
- SEInvalidTemplateException

## God Nodes (most connected - your core abstractions)
1. `SEInvalidRenderedFileException` - 6 edges
2. `RenderedFile` - 6 edges
3. `SEInvalidTemplateException` - 6 edges
4. `Template` - 6 edges
5. `SERenderedFileInvalidTemplateId` - 3 edges
6. `SERenderedFileInvalidTemplateVersion` - 3 edges
7. `SERenderedFileInvalidText` - 3 edges
8. `SETemplateInvalidId` - 3 edges
9. `SETemplateInvalidPath` - 3 edges
10. `SETemplateInvalidVersion` - 3 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (10 total, 8 thin omitted)

### Community 1 - "SEInvalidRenderedFileException"
Cohesion: 0.24
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 3 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

## Knowledge Gaps
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Template` connect `Template` to `template.py`?**
  _High betweenness centrality (0.139) - this node is a cross-community bridge._
- **Why does `RenderedFile` connect `RenderedFile` to `template.py`?**
  _High betweenness centrality (0.132) - this node is a cross-community bridge._