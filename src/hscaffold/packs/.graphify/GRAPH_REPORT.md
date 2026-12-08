# Graph Report - packs

## Corpus Check
- 5 files · ~1,873 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 113 nodes · 138 edges · 13 communities (0 shown, 13 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- LanguagePack
- PythonPack

## God Nodes (most connected - your core abstractions)
1. `PythonPack` - 20 edges
2. `LanguagePack` - 17 edges
3. `Interface of a language pack (I-T02-01), which teaches the engine one language.…` - 1 edges
4. `Create the pack. Args: logger (Optional[Logger]): Logger to use, a default one…` - 1 edges
5. `Describe the pack. Returns: PackDescription: Its id, name, extensions,…` - 1 edges
6. `Recognise the language in a folder. Args: folder (Path): The folder to look in.…` - 1 edges
7. `List the files of the project skeleton, without writing any. Args: config…` - 1 edges
8. `List the commands of one toolchain. Args: toolchain (str): The toolchain, one…` - 1 edges
9. `List the commands that check the changed paths. Args: changed_paths…` - 1 edges
10. `List the commands of the hooks for one file. Args: path (str): The path of the…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `PythonPack` --inherits--> `LanguagePack`  [EXTRACTED]
  python/python.py → language_pack.py

## Import Cycles
- None detected.

## Communities (13 total, 13 thin omitted)

## Knowledge Gaps
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PythonPack` connect `PythonPack` to `LanguagePack`, `python.py`, `._unknown_toolchain`, `.read_settings`, `.__init__`, `.describe`, `.rules`?**
  _High betweenness centrality (0.666) - this node is a cross-community bridge._
- **Should `LanguagePack` be split into smaller, more focused modules?**
  _Cohesion score 0.08307692307692308 - nodes in this community are weakly interconnected._
- **Why does `LanguagePack` connect `LanguagePack` to `python.py`, `PythonPack`, `.ci_steps`, `.read_settings`?**
  _High betweenness centrality (0.568) - this node is a cross-community bridge._
- **Should `python.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13852813852813853 - nodes in this community are weakly interconnected._
- **Should `PythonPack` be split into smaller, more focused modules?**
  _Cohesion score 0.13157894736842105 - nodes in this community are weakly interconnected._