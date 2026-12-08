# Graph Report - config

## Corpus Check
- 4 files · ~1,190 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 55 nodes · 74 edges · 11 communities (1 shown, 10 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SEHarnessFileError
- HarnessConfigFile

## God Nodes (most connected - your core abstractions)
1. `HarnessConfigFile` - 12 edges
2. `SEHarnessFileError` - 7 edges
3. `SEHarnessFileMissing` - 3 edges
4. `SEHarnessFileUnparsable` - 3 edges
5. `SEHarnessFileUnreadable` - 3 edges
6. `SEHarnessFileUnwritable` - 3 edges
7. `Base class for every error raised while reading or writing harness.yaml.` - 1 edges
8. `Raised when harness.yaml does not exist at the path given.` - 1 edges
9. `Raised when harness.yaml is not valid YAML.` - 1 edges
10. `Raised when harness.yaml exists but cannot be read.` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (11 total, 10 thin omitted)

### Community 0 - "SEHarnessFileError"
Cohesion: 0.21
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

## Knowledge Gaps
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HarnessConfigFile` connect `HarnessConfigFile` to `harness_config_file.py`, `.write`, `.load`, `._find_credential`, `.__init__`, `Path`, `._read`?**
  _High betweenness centrality (0.346) - this node is a cross-community bridge._