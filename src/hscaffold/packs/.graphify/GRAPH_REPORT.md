# Graph Report - packs

## Corpus Check
- 4 files · ~678 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 58 nodes · 59 edges · 11 communities (0 shown, 11 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- LanguagePack

## God Nodes (most connected - your core abstractions)
1. `LanguagePack` - 16 edges
2. `Interface of a language pack (I-T02-01), which teaches the engine one language.…` - 1 edges
3. `Create the pack. Args: logger (Optional[Logger]): Logger to use, a default one…` - 1 edges
4. `Describe the pack. Returns: PackDescription: Its id, name, extensions,…` - 1 edges
5. `Recognise the language in a folder. Args: folder (Path): The folder to look in.…` - 1 edges
6. `List the files of the project skeleton, without writing any. Args: config…` - 1 edges
7. `List the commands of one toolchain. Args: toolchain (str): The toolchain, one…` - 1 edges
8. `List the commands that check the changed paths. Args: changed_paths…` - 1 edges
9. `List the commands of the hooks for one file. Args: path (str): The path of the…` - 1 edges
10. `List the steps of the continuous integration. Args: config (HarnessConfig): The…` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (11 total, 11 thin omitted)

## Knowledge Gaps
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `LanguagePack` connect `LanguagePack` to `language_pack.py`, `.ci_steps`, `.checks`, `.read_settings`, `.scan`, `.describe`, `.rules`?**
  _High betweenness centrality (0.783) - this node is a cross-community bridge._
- **Should `language_pack.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._