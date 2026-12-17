# Graph Report - registry

## Corpus Check
- 17 files · ~7,278 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 261 nodes · 400 edges · 19 communities (3 shown, 16 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Registry
- PackSource
- PackRepository
- SEPackSourceError
- PackStore
- PackManifestFile
- PackLockFile
- registry_errors.py
- vendor.yaml

## God Nodes (most connected - your core abstractions)
1. `PackSource` - 23 edges
2. `Registry` - 21 edges
3. `SEPackSourceError` - 13 edges
4. `PackRepository` - 13 edges
5. `PackStore` - 12 edges
6. `PackLockFile` - 8 edges
7. `PackManifestFile` - 8 edges
8. `SERegistryError` - 7 edges
9. `SERegistryContractError` - 3 edges
10. `SERegistryDuplicateNameError` - 3 edges

## Surprising Connections (you probably didn't know these)
- `Registry` --uses--> `PackSource`  [INFERRED]
  registry.py → source/source.py
- `PackSource` --uses--> `PackLockFile`  [INFERRED]
  source/source.py → source/lock/lock.py
- `PackSource` --uses--> `PackManifestFile`  [INFERRED]
  source/source.py → source/manifest/manifest.py
- `PackSource` --uses--> `PackRepository`  [INFERRED]
  source/source.py → source/repository/repository.py
- `PackSource` --uses--> `PackStore`  [INFERRED]
  source/source.py → source/store/store.py

## Import Cycles
- None detected.

## Communities (19 total, 16 thin omitted)

### Community 4 - "SEPackSourceError"
Cohesion: 0.11
Nodes (11): SEPackSourceCredentialError, SEPackSourceEngineRangeError, SEPackSourceError, SEPackSourceLockError, SEPackSourceManifestError, SEPackSourceNotNeutralError, SEPackSourceReadError, SEPackSourceSignatureError (+3 more)

### Community 8 - "registry_errors.py"
Cohesion: 0.19
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 10 - "vendor.yaml"
Cohesion: 0.50
Nodes (3): models, providers, tools

## Knowledge Gaps
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PackSource` connect `PackSource` to `source.py`, `Registry`, `PackRepository`, `PackStore`, `PackManifestFile`, `PackLockFile`?**
  _High betweenness centrality (0.563) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `PackSource` (e.g. with `Registry` and `PackLockFile`) actually correct?**
  _`PackSource` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `source.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06565656565656566 - nodes in this community are weakly interconnected._
- **Why does `Registry` connect `Registry` to `source.py`, `.fetch`, `PackSource`?**
  _High betweenness centrality (0.279) - this node is a cross-community bridge._
- **Should `Registry` be split into smaller, more focused modules?**
  _Cohesion score 0.08362369337979095 - nodes in this community are weakly interconnected._
- **Why does `PackRepository` connect `PackRepository` to `source.py`, `PackSource`?**
  _High betweenness centrality (0.171) - this node is a cross-community bridge._
- **Should `PackSource` be split into smaller, more focused modules?**
  _Cohesion score 0.09103840682788052 - nodes in this community are weakly interconnected._