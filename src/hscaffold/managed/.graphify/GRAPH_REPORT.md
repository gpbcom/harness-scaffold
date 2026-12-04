# Graph Report - managed

## Corpus Check
- 8 files · ~1,329 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 69 nodes · 84 edges · 10 communities (2 shown, 8 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TemplateRenderer
- TextFile
- SETemplateError
- SETextFileError

## God Nodes (most connected - your core abstractions)
1. `TemplateRenderer` - 9 edges
2. `TextFile` - 8 edges
3. `SETemplateError` - 6 edges
4. `SETextFileError` - 5 edges
5. `SETemplateNotFound` - 3 edges
6. `SETemplateVariableInvalid` - 3 edges
7. `SETemplateVariableMissing` - 3 edges
8. `SETextFileUnreadable` - 3 edges
9. `SETextFileUnwritable` - 3 edges
10. `Base class for every error raised while finding or rendering a template.` - 1 edges

## Surprising Connections (you probably didn't know these)
- `TemplateRenderer` --uses--> `TextFile`  [INFERRED]
  templates/template_renderer.py → texts/text_file.py

## Import Cycles
- None detected.

## Communities (10 total, 8 thin omitted)

### Community 3 - "SETemplateError"
Cohesion: 0.27
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 4 - "SETextFileError"
Cohesion: 0.28
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

## Knowledge Gaps
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TemplateRenderer` connect `TemplateRenderer` to `template_renderer.py`, `TextFile`, `.__init__`?**
  _High betweenness centrality (0.246) - this node is a cross-community bridge._
- **Why does `TextFile` connect `TextFile` to `TemplateRenderer`, `template_renderer.py`, `.__init__`?**
  _High betweenness centrality (0.181) - this node is a cross-community bridge._