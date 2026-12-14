# Graph Report - typescript

## Corpus Check
- 18 files · ~7,190 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 246 nodes · 332 edges · 19 communities (2 shown, 17 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 8 edges (avg confidence: 0.95)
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
- TypeScriptRuleCatalog
- rules

## God Nodes (most connected - your core abstractions)
1. `TypeScriptPack` - 29 edges
2. `TypeScriptCodeItemScanner` - 15 edges
3. `SettingReader` - 13 edges
4. `EslintSettingReader` - 12 edges
5. `TypeScriptToolchain` - 10 edges
6. `TsconfigSettingReader` - 9 edges
7. `PrettierSettingReader` - 7 edges
8. `TypeScriptSkeleton` - 7 edges
9. `TypeScriptRuleCatalog` - 5 edges
10. `options` - 4 edges

## Surprising Connections (you probably didn't know these)
- `TypeScriptPack` --uses--> `TypeScriptCodeItemScanner`  [INFERRED]
  pack.py → code/item/scanner.py
- `TypeScriptPack` --uses--> `TypeScriptRuleCatalog`  [INFERRED]
  pack.py → rule/catalog.py
- `TypeScriptPack` --uses--> `EslintSettingReader`  [INFERRED]
  pack.py → settings/eslint.py
- `TypeScriptPack` --uses--> `PrettierSettingReader`  [INFERRED]
  pack.py → settings/prettier.py
- `TypeScriptPack` --uses--> `SettingReader`  [INFERRED]
  pack.py → settings/reader.py

## Import Cycles
- None detected.

## Communities (19 total, 17 thin omitted)

### Community 9 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 11 - "rules"
Cohesion: 0.40
Nodes (4): rules, enforcers, name, statement

## Knowledge Gaps
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TypeScriptPack` connect `TypeScriptPack` to `pack.py`, `TypeScriptCodeItemScanner`, `EslintSettingReader`, `SettingReader`, `TypeScriptToolchain`, `TsconfigSettingReader`, `TypeScriptSkeleton`, `PrettierSettingReader`, `TypeScriptRuleCatalog`?**
  _High betweenness centrality (0.636) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `TypeScriptPack` (e.g. with `TypeScriptCodeItemScanner` and `TypeScriptRuleCatalog`) actually correct?**
  _`TypeScriptPack` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `TypeScriptPack` be split into smaller, more focused modules?**
  _Cohesion score 0.05142857142857143 - nodes in this community are weakly interconnected._
- **Why does `TypeScriptCodeItemScanner` connect `TypeScriptCodeItemScanner` to `TypeScriptPack`, `pack.py`?**
  _High betweenness centrality (0.193) - this node is a cross-community bridge._
- **Should `pack.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09815078236130868 - nodes in this community are weakly interconnected._
- **Why does `EslintSettingReader` connect `EslintSettingReader` to `TypeScriptPack`, `pack.py`, `SettingReader`?**
  _High betweenness centrality (0.146) - this node is a cross-community bridge._
- **Should `TypeScriptCodeItemScanner` be split into smaller, more focused modules?**
  _Cohesion score 0.10582010582010581 - nodes in this community are weakly interconnected._