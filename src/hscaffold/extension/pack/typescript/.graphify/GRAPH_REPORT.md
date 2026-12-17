# Graph Report - typescript

## Corpus Check
- 16 files · ~7,113 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 249 nodes · 331 edges · 18 communities (3 shown, 15 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TypeScriptPack
- TypeScriptCodeItemScanner
- EslintSettingReader
- SettingReader
- TypeScriptToolchain
- TsconfigSettingReader
- checks
- TypeScriptSkeleton
- PrettierSettingReader
- options
- rules

## God Nodes (most connected - your core abstractions)
1. `TypeScriptPack` - 28 edges
2. `TypeScriptCodeItemScanner` - 15 edges
3. `SettingReader` - 13 edges
4. `EslintSettingReader` - 12 edges
5. `TypeScriptToolchain` - 10 edges
6. `TsconfigSettingReader` - 9 edges
7. `PrettierSettingReader` - 7 edges
8. `TypeScriptSkeleton` - 7 edges
9. `checks` - 6 edges
10. `formatters` - 5 edges

## Surprising Connections (you probably didn't know these)
- `TypeScriptPack` --uses--> `TypeScriptCodeItemScanner`  [INFERRED]
  typescript.py → code/scanner.py
- `TypeScriptPack` --uses--> `EslintSettingReader`  [INFERRED]
  typescript.py → settings/eslint.py
- `TypeScriptPack` --uses--> `PrettierSettingReader`  [INFERRED]
  typescript.py → settings/prettier.py
- `TypeScriptPack` --uses--> `SettingReader`  [INFERRED]
  typescript.py → settings/reader.py
- `TypeScriptPack` --uses--> `TsconfigSettingReader`  [INFERRED]
  typescript.py → settings/tsconfig.py

## Import Cycles
- None detected.

## Communities (18 total, 15 thin omitted)

### Community 7 - "checks"
Cohesion: 0.15
Nodes (12): checks, command, cost-class, name, needs, pattern, formatters, command (+4 more)

### Community 10 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 12 - "rules"
Cohesion: 0.40
Nodes (4): rules, enforcers, name, statement

## Knowledge Gaps
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TypeScriptPack` connect `TypeScriptPack` to `typescript.py`, `TypeScriptCodeItemScanner`, `EslintSettingReader`, `SettingReader`, `TypeScriptToolchain`, `TsconfigSettingReader`, `TypeScriptSkeleton`, `PrettierSettingReader`, `.skeleton`?**
  _High betweenness centrality (0.568) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `TypeScriptPack` (e.g. with `TypeScriptCodeItemScanner` and `EslintSettingReader`) actually correct?**
  _`TypeScriptPack` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `TypeScriptPack` be split into smaller, more focused modules?**
  _Cohesion score 0.06097560975609756 - nodes in this community are weakly interconnected._
- **Why does `TypeScriptCodeItemScanner` connect `TypeScriptCodeItemScanner` to `TypeScriptPack`, `typescript.py`?**
  _High betweenness centrality (0.181) - this node is a cross-community bridge._
- **Should `typescript.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09246088193456614 - nodes in this community are weakly interconnected._
- **Why does `EslintSettingReader` connect `EslintSettingReader` to `TypeScriptPack`, `typescript.py`, `SettingReader`?**
  _High betweenness centrality (0.137) - this node is a cross-community bridge._
- **Should `TypeScriptCodeItemScanner` be split into smaller, more focused modules?**
  _Cohesion score 0.10582010582010581 - nodes in this community are weakly interconnected._