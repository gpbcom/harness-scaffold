# Graph Report - terminal

## Corpus Check
- 2 files · ~171 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 13 nodes · 11 edges · 5 communities (0 shown, 5 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- VersionFlag

## God Nodes (most connected - your core abstractions)
1. `VersionFlag` - 4 edges
2. `Print the name and version of the command line. Attributes: name (str): Name of…` - 1 edges
3. `Create the flag. Args: name (str): Name of the command line. version (str):…` - 1 edges
4. `Write the version to standard output and stop when the flag is given. Args:…` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (5 total, 5 thin omitted)

## Knowledge Gaps
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `VersionFlag` connect `VersionFlag` to `version_flag.py`, `.__init__`, `.show`?**
  _High betweenness centrality (0.652) - this node is a cross-community bridge._