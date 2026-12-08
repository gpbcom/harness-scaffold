# Graph Report - config

## Corpus Check
- 4 files · ~1,064 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 51 nodes · 68 edges · 12 communities (0 shown, 12 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- HarnessConfigFile
- harness_file_errors.py
- SEHarnessFileError
- SEHarnessFileUnparsable
- SEHarnessFileUnreadable
- SEHarnessFileUnwritable

## God Nodes (most connected - your core abstractions)
1. `HarnessConfigFile` - 11 edges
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
- `SEHarnessFileMissing` --inherits--> `SEHarnessFileError`  [EXTRACTED]
  exceptions/harness_file_errors.py → exceptions/harness_file_errors.py  _Bridges community 5 → community 4_
- `SEHarnessFileUnparsable` --inherits--> `SEHarnessFileError`  [EXTRACTED]
  exceptions/harness_file_errors.py → exceptions/harness_file_errors.py  _Bridges community 5 → community 6_
- `SEHarnessFileUnreadable` --inherits--> `SEHarnessFileError`  [EXTRACTED]
  exceptions/harness_file_errors.py → exceptions/harness_file_errors.py  _Bridges community 5 → community 7_
- `SEHarnessFileUnwritable` --inherits--> `SEHarnessFileError`  [EXTRACTED]
  exceptions/harness_file_errors.py → exceptions/harness_file_errors.py  _Bridges community 5 → community 8_

## Import Cycles
- None detected.

## Communities (12 total, 12 thin omitted)

## Knowledge Gaps
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HarnessConfigFile` connect `HarnessConfigFile` to `.read_data`, `harness_config_file.py`, `.load`, `._parse`?**
  _High betweenness centrality (0.322) - this node is a cross-community bridge._
- **Why does `SEHarnessFileError` connect `SEHarnessFileError` to `SEHarnessFileUnwritable`, `harness_file_errors.py`, `SEHarnessFileUnparsable`, `SEHarnessFileUnreadable`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Why does `SEHarnessFileMissing` connect `harness_file_errors.py` to `SEHarnessFileError`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._