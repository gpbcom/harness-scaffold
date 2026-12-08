# Graph Report - packs

## Corpus Check
- 18 files · ~8,879 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 330 nodes · 458 edges · 19 communities (2 shown, 17 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TypeScriptPack
- PythonPack
- LanguagePack
- TypeScriptCodeItemScanner
- EslintSettingReader
- TypeScriptToolchain
- SettingReader
- TsconfigSettingReader
- TypeScriptSkeleton
- PrettierSettingReader
- options
- topics

## God Nodes (most connected - your core abstractions)
1. `TypeScriptPack` - 28 edges
2. `PythonPack` - 20 edges
3. `LanguagePack` - 18 edges
4. `TypeScriptCodeItemScanner` - 15 edges
5. `SettingReader` - 13 edges
6. `EslintSettingReader` - 12 edges
7. `TypeScriptToolchain` - 10 edges
8. `TsconfigSettingReader` - 9 edges
9. `PrettierSettingReader` - 7 edges
10. `TypeScriptSkeleton` - 7 edges

## Surprising Connections (you probably didn't know these)
- `PythonPack` --inherits--> `LanguagePack`  [EXTRACTED]
  python/python.py → language_pack.py
- `TypeScriptPack` --inherits--> `LanguagePack`  [EXTRACTED]
  typescript/typescript_pack.py → language_pack.py
- `TypeScriptPack` --uses--> `TypeScriptCodeItemScanner`  [INFERRED]
  typescript/typescript_pack.py → typescript/code_items/code_item_scanner.py
- `TypeScriptPack` --uses--> `EslintSettingReader`  [INFERRED]
  typescript/typescript_pack.py → typescript/settings/setting_eslint.py
- `TypeScriptPack` --uses--> `PrettierSettingReader`  [INFERRED]
  typescript/typescript_pack.py → typescript/settings/setting_prettier.py

## Import Cycles
- None detected.

## Communities (19 total, 17 thin omitted)

### Community 11 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 12 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

## Knowledge Gaps
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TypeScriptPack` connect `TypeScriptPack` to `typescript_pack.py`, `LanguagePack`, `TypeScriptCodeItemScanner`, `EslintSettingReader`, `TypeScriptToolchain`, `SettingReader`, `TsconfigSettingReader`, `TypeScriptSkeleton`, `PrettierSettingReader`?**
  _High betweenness centrality (0.613) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `TypeScriptPack` (e.g. with `TypeScriptCodeItemScanner` and `EslintSettingReader`) actually correct?**
  _`TypeScriptPack` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `TypeScriptPack` be split into smaller, more focused modules?**
  _Cohesion score 0.05272108843537415 - nodes in this community are weakly interconnected._
- **Why does `LanguagePack` connect `LanguagePack` to `TypeScriptPack`, `PythonPack`, `typescript_pack.py`?**
  _High betweenness centrality (0.367) - this node is a cross-community bridge._
- **Should `PythonPack` be split into smaller, more focused modules?**
  _Cohesion score 0.05230496453900709 - nodes in this community are weakly interconnected._
- **Why does `PythonPack` connect `PythonPack` to `typescript_pack.py`, `LanguagePack`?**
  _High betweenness centrality (0.247) - this node is a cross-community bridge._
- **Should `typescript_pack.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11614401858304298 - nodes in this community are weakly interconnected._