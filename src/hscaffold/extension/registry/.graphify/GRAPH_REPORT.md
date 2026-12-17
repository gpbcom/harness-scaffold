# Graph Report - registry

## Corpus Check
- 24 files · ~7,910 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 303 nodes · 461 edges · 25 communities (3 shown, 22 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 12 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- PackSource
- Registry
- SEPackSourceError
- PackStore
- PackRepository
- EntryPointScanner
- PackLockFile
- registry_errors.py
- ContractVerifier
- NeutralityCheck
- TagSignature
- ContentDigest
- PackManifestFile
- vendor.yaml

## God Nodes (most connected - your core abstractions)
1. `PackSource` - 26 edges
2. `Registry` - 18 edges
3. `SEPackSourceError` - 13 edges
4. `PackStore` - 11 edges
5. `PackRepository` - 9 edges
6. `ContractVerifier` - 8 edges
7. `PackLockFile` - 8 edges
8. `NeutralityCheck` - 8 edges
9. `ContentDigest` - 8 edges
10. `EntryPointScanner` - 7 edges

## Surprising Connections (you probably didn't know these)
- `Registry` --uses--> `PackSource`  [INFERRED]
  registry.py → source/source.py
- `Registry` --uses--> `ContractVerifier`  [INFERRED]
  registry.py → contract.py
- `Registry` --uses--> `EntryPointScanner`  [INFERRED]
  registry.py → entry_point.py
- `PackSource` --uses--> `PackLockFile`  [INFERRED]
  source/source.py → source/lock/lock.py
- `PackSource` --uses--> `PackManifestFile`  [INFERRED]
  source/source.py → source/manifest/manifest.py

## Import Cycles
- None detected.

## Communities (25 total, 22 thin omitted)

### Community 3 - "SEPackSourceError"
Cohesion: 0.12
Nodes (11): SEPackSourceCredentialError, SEPackSourceEngineRangeError, SEPackSourceError, SEPackSourceLockError, SEPackSourceManifestError, SEPackSourceNotNeutralError, SEPackSourceReadError, SEPackSourceSignatureError (+3 more)

### Community 8 - "registry_errors.py"
Cohesion: 0.19
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 14 - "vendor.yaml"
Cohesion: 0.50
Nodes (3): models, providers, tools

## Knowledge Gaps
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PackSource` connect `PackSource` to `source.py`, `Registry`, `PackStore`, `PackRepository`, `EntryPointScanner`, `PackLockFile`, `NeutralityCheck`, `TagSignature`, `ContentDigest`, `PackManifestFile`?**
  _High betweenness centrality (0.545) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `PackSource` (e.g. with `Registry` and `PackLockFile`) actually correct?**
  _`PackSource` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `source.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07138047138047138 - nodes in this community are weakly interconnected._
- **Why does `Registry` connect `Registry` to `source.py`, `ContractVerifier`, `EntryPointScanner`, `PackSource`?**
  _High betweenness centrality (0.235) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Registry` (e.g. with `ContractVerifier` and `EntryPointScanner`) actually correct?**
  _`Registry` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `PackSource` be split into smaller, more focused modules?**
  _Cohesion score 0.09103840682788052 - nodes in this community are weakly interconnected._
- **Why does `PackStore` connect `PackStore` to `source.py`, `PackSource`, `ContentDigest`?**
  _High betweenness centrality (0.114) - this node is a cross-community bridge._