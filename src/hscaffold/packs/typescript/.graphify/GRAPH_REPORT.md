# Graph Report - typescript

## Corpus Check
- 13 files · ~6,985 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 228 nodes · 313 edges · 14 communities (1 shown, 13 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TypeScriptPack
- TypeScriptCodeItemScanner
- EslintSettingReader
- SettingReader
- TypeScriptToolchain
- TsconfigSettingReader
- TypeScriptSkeleton
- PrettierSettingReader
- options

## God Nodes (most connected - your core abstractions)
1. `TypeScriptPack` - 28 edges
2. `TypeScriptCodeItemScanner` - 15 edges
3. `SettingReader` - 13 edges
4. `EslintSettingReader` - 12 edges
5. `TypeScriptToolchain` - 10 edges
6. `TsconfigSettingReader` - 9 edges
7. `PrettierSettingReader` - 7 edges
8. `TypeScriptSkeleton` - 7 edges
9. `options` - 4 edges
10. `topics` - 3 edges

## Surprising Connections (you probably didn't know these)
- `TypeScriptPack` --uses--> `TypeScriptCodeItemScanner`  [INFERRED]
  typescript_pack.py → code_items/code_item_scanner.py
- `TypeScriptPack` --uses--> `EslintSettingReader`  [INFERRED]
  typescript_pack.py → settings/setting_eslint.py
- `TypeScriptPack` --uses--> `PrettierSettingReader`  [INFERRED]
  typescript_pack.py → settings/setting_prettier.py
- `TypeScriptPack` --uses--> `SettingReader`  [INFERRED]
  typescript_pack.py → settings/setting_reader.py
- `TypeScriptPack` --uses--> `TsconfigSettingReader`  [INFERRED]
  typescript_pack.py → settings/setting_tsconfig.py

## Import Cycles
- None detected.

## Communities (14 total, 13 thin omitted)

### Community 9 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

## Knowledge Gaps
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TypeScriptPack` connect `TypeScriptPack` to `typescript_pack.py`, `TypeScriptCodeItemScanner`, `EslintSettingReader`, `SettingReader`, `TypeScriptToolchain`, `TsconfigSettingReader`, `TypeScriptSkeleton`, `PrettierSettingReader`?**
  _High betweenness centrality (0.669) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `TypeScriptPack` (e.g. with `TypeScriptCodeItemScanner` and `EslintSettingReader`) actually correct?**
  _`TypeScriptPack` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `TypeScriptPack` be split into smaller, more focused modules?**
  _Cohesion score 0.05142857142857143 - nodes in this community are weakly interconnected._
- **Why does `TypeScriptCodeItemScanner` connect `TypeScriptCodeItemScanner` to `TypeScriptPack`, `typescript_pack.py`?**
  _High betweenness centrality (0.214) - this node is a cross-community bridge._
- **Should `typescript_pack.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Why does `EslintSettingReader` connect `EslintSettingReader` to `TypeScriptPack`, `typescript_pack.py`, `SettingReader`?**
  _High betweenness centrality (0.162) - this node is a cross-community bridge._
- **Should `TypeScriptCodeItemScanner` be split into smaller, more focused modules?**
  _Cohesion score 0.10582010582010581 - nodes in this community are weakly interconnected._