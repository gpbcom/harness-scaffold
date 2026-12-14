# Graph Report - pack

## Corpus Check
- 28 files · ~10,359 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 395 nodes · 526 edges · 29 communities (6 shown, 23 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 8 edges (avg confidence: 0.95)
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
- checks
- PythonRuleCatalog
- checks
- TypeScriptSkeleton
- PrettierSettingReader
- options
- topics
- TypeScriptRuleCatalog
- rules
- rules

## God Nodes (most connected - your core abstractions)
1. `TypeScriptPack` - 28 edges
2. `PythonPack` - 21 edges
3. `LanguagePack` - 18 edges
4. `TypeScriptCodeItemScanner` - 15 edges
5. `SettingReader` - 13 edges
6. `EslintSettingReader` - 12 edges
7. `TypeScriptToolchain` - 10 edges
8. `TsconfigSettingReader` - 9 edges
9. `PythonRuleCatalog` - 7 edges
10. `PrettierSettingReader` - 7 edges

## Surprising Connections (you probably didn't know these)
- `PythonPack` --inherits--> `LanguagePack`  [EXTRACTED]
  python/python.py → pack.py
- `TypeScriptPack` --inherits--> `LanguagePack`  [EXTRACTED]
  typescript/pack.py → pack.py
- `PythonPack` --uses--> `PythonRuleCatalog`  [INFERRED]
  python/python.py → python/rule/catalog.py
- `TypeScriptPack` --uses--> `TypeScriptCodeItemScanner`  [INFERRED]
  typescript/pack.py → typescript/code/item/scanner.py
- `TypeScriptPack` --uses--> `EslintSettingReader`  [INFERRED]
  typescript/pack.py → typescript/settings/eslint.py

## Import Cycles
- None detected.

## Communities (29 total, 23 thin omitted)

### Community 9 - "checks"
Cohesion: 0.15
Nodes (12): checks, command, cost-class, name, needs, pattern, formatters, command (+4 more)

### Community 11 - "checks"
Cohesion: 0.15
Nodes (12): checks, command, cost-class, name, needs, pattern, formatters, command (+4 more)

### Community 14 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 15 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 17 - "rules"
Cohesion: 0.40
Nodes (4): rules, family, name, statement

### Community 18 - "rules"
Cohesion: 0.40
Nodes (4): rules, enforcers, name, statement

## Knowledge Gaps
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TypeScriptPack` connect `TypeScriptPack` to `typescript/pack.py`, `LanguagePack`, `TypeScriptCodeItemScanner`, `EslintSettingReader`, `TypeScriptToolchain`, `SettingReader`, `TsconfigSettingReader`, `TypeScriptSkeleton`, `PrettierSettingReader`?**
  _High betweenness centrality (0.450) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `TypeScriptPack` (e.g. with `TypeScriptCodeItemScanner` and `EslintSettingReader`) actually correct?**
  _`TypeScriptPack` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `TypeScriptPack` be split into smaller, more focused modules?**
  _Cohesion score 0.05272108843537415 - nodes in this community are weakly interconnected._
- **Why does `LanguagePack` connect `LanguagePack` to `TypeScriptPack`, `PythonPack`, `typescript/pack.py`?**
  _High betweenness centrality (0.283) - this node is a cross-community bridge._
- **Should `PythonPack` be split into smaller, more focused modules?**
  _Cohesion score 0.05230496453900709 - nodes in this community are weakly interconnected._
- **Why does `PythonPack` connect `PythonPack` to `PythonRuleCatalog`, `typescript/pack.py`, `LanguagePack`?**
  _High betweenness centrality (0.211) - this node is a cross-community bridge._
- **Should `typescript/pack.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10917874396135266 - nodes in this community are weakly interconnected._