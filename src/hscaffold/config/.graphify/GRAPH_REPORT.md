# Graph Report - config

## Corpus Check
- 5 files · ~1,083 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 57 nodes · 74 edges · 8 communities (1 shown, 7 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SEHarnessFileError
- HarnessConfigLoader
- HarnessConfigWriter

## God Nodes (most connected - your core abstractions)
1. `SEHarnessFileError` - 7 edges
2. `HarnessConfigLoader` - 7 edges
3. `HarnessConfigWriter` - 6 edges
4. `SEHarnessFileMissing` - 3 edges
5. `SEHarnessFileUnparsable` - 3 edges
6. `SEHarnessFileUnreadable` - 3 edges
7. `SEHarnessFileUnwritable` - 3 edges
8. `Base class for every error raised while reading or writing harness.yaml.` - 1 edges
9. `Raised when harness.yaml does not exist at the path given.` - 1 edges
10. `Raised when harness.yaml is not valid YAML.` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (8 total, 7 thin omitted)

### Community 0 - "SEHarnessFileError"
Cohesion: 0.21
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HarnessConfigLoader` connect `HarnessConfigLoader` to `harness_config_loader.py`, `.__init__`?**
  _High betweenness centrality (0.278) - this node is a cross-community bridge._
- **Why does `HarnessConfigWriter` connect `HarnessConfigWriter` to `harness_config_loader.py`, `.__init__`?**
  _High betweenness centrality (0.256) - this node is a cross-community bridge._