# Graph Report - catalog

## Corpus Check
- 14 files · ~2,290 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 118 nodes · 157 edges · 14 communities (4 shown, 10 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ProviderCatalog
- SEInvalidProviderCatalogException
- ReasoningKind
- ModelEntry
- SEInvalidModelEntryException
- SEInvalidReasoningSettingException

## God Nodes (most connected - your core abstractions)
1. `ProviderCatalog` - 13 edges
2. `SEInvalidProviderCatalogException` - 11 edges
3. `ModelEntry` - 9 edges
4. `ReasoningKind` - 8 edges
5. `ReasoningLevel` - 8 edges
6. `ReasoningSetting` - 8 edges
7. `SEInvalidModelEntryException` - 7 edges
8. `SEInvalidReasoningSettingException` - 6 edges
9. `SEModelEntryInvalidContextTokens` - 3 edges
10. `SEModelEntryInvalidName` - 3 edges

## Surprising Connections (you probably didn't know these)
- `ProviderCatalog` --uses--> `ModelEntry`  [INFERRED]
  provider/provider.py → entry/entry.py
- `ProviderCatalog` --uses--> `ReasoningKind`  [INFERRED]
  provider/provider.py → enums.py
- `ProviderCatalog` --uses--> `ReasoningLevel`  [INFERRED]
  provider/provider.py → enums.py
- `ReasoningSetting` --uses--> `ReasoningKind`  [INFERRED]
  setting/setting.py → enums.py
- `ReasoningSetting` --uses--> `ReasoningLevel`  [INFERRED]
  setting/setting.py → enums.py

## Import Cycles
- None detected.

## Communities (14 total, 10 thin omitted)

### Community 1 - "SEInvalidProviderCatalogException"
Cohesion: 0.14
Nodes (9): SEInvalidProviderCatalogException, SEProviderCatalogInvalidModels, SEProviderCatalogInvalidProvider, SEProviderCatalogInvalidReasoning, SEProviderCatalogInvalidReasoningKind, SEProviderCatalogInvalidTiers, SEProviderCatalogInvalidVersion, SEProviderCatalogReasoningMismatch (+1 more)

### Community 2 - "ReasoningKind"
Cohesion: 0.16
Nodes (3): ReasoningKind, ReasoningLevel, ReasoningSetting

### Community 5 - "SEInvalidModelEntryException"
Cohesion: 0.23
Nodes (5): SEInvalidModelEntryException, SEModelEntryInvalidContextTokens, SEModelEntryInvalidName, SEModelEntryInvalidPrice, SEModelEntryInvalidTurnLimit

### Community 6 - "SEInvalidReasoningSettingException"
Cohesion: 0.24
Nodes (4): SEInvalidReasoningSettingException, SEReasoningSettingInvalidKind, SEReasoningSettingInvalidLevel, SEReasoningSettingInvalidValue

## Knowledge Gaps
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProviderCatalog` connect `ProviderCatalog` to `ReasoningKind`, `ModelEntry`, `provider.py`?**
  _High betweenness centrality (0.186) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `ProviderCatalog` (e.g. with `ModelEntry` and `ReasoningKind`) actually correct?**
  _`ProviderCatalog` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `ProviderCatalog` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `ModelEntry` connect `ModelEntry` to `ProviderCatalog`, `provider.py`?**
  _High betweenness centrality (0.106) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `ReasoningKind` (e.g. with `ProviderCatalog` and `ReasoningSetting`) actually correct?**
  _`ReasoningKind` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `SEInvalidProviderCatalogException` be split into smaller, more focused modules?**
  _Cohesion score 0.14210526315789473 - nodes in this community are weakly interconnected._
- **Why does `ReasoningKind` connect `ReasoningKind` to `ProviderCatalog`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._