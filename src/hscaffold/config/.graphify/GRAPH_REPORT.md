# Graph Report - config

## Corpus Check
- 4 files · ~2,125 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 70 nodes · 108 edges · 12 communities (1 shown, 11 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- harness_file_errors.py
- HarnessConfigFile

## God Nodes (most connected - your core abstractions)
1. `HarnessConfigFile` - 17 edges
2. `SEHarnessFileError` - 8 edges
3. `SEHarnessFileKeyInvalid` - 3 edges
4. `SEHarnessFileMissing` - 3 edges
5. `SEHarnessFileUnparsable` - 3 edges
6. `SEHarnessFileUnreadable` - 3 edges
7. `SEHarnessFileUnwritable` - 3 edges
8. `Base class for every error raised while reading or writing harness.yaml.` - 1 edges
9. `Raised when a key or a value written to harness.yaml is refused. Attributes:…` - 1 edges
10. `Raised when harness.yaml does not exist at the path given.` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (12 total, 11 thin omitted)

### Community 0 - "harness_file_errors.py"
Cohesion: 0.15
Nodes (6): SEHarnessFileError, SEHarnessFileKeyInvalid, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

## Knowledge Gaps
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HarnessConfigFile` connect `HarnessConfigFile` to `harness_config_file.py`, `._refuse_key`, `._find_credential`, `.load`, `.write_keys`, `.__init__`, `Path`, `._parse`?**
  _High betweenness centrality (0.612) - this node is a cross-community bridge._