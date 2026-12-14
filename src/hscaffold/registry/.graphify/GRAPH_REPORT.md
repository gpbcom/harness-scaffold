# Graph Report - registry

## Corpus Check
- 24 files · ~7,938 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 303 nodes · 460 edges · 25 communities (3 shown, 22 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 11 edges (avg confidence: 0.95)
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
- TagSignature
- NeutralityCheck
- ContentDigest
- PackManifestFile
- vendor.yaml

## God Nodes (most connected - your core abstractions)
1. `PackSource` - 25 edges
2. `Registry` - 18 edges
3. `SEPackSourceError` - 13 edges
4. `PackStore` - 11 edges
5. `PackRepository` - 9 edges
6. `ContractVerifier` - 8 edges
7. `ContentDigest` - 8 edges
8. `PackLockFile` - 8 edges
9. `NeutralityCheck` - 8 edges
10. `EntryPointScanner` - 7 edges

## Surprising Connections (you probably didn't know these)
- `Registry` --uses--> `PackSource`  [INFERRED]
  registry.py → source/source.py
- `Registry` --uses--> `ContractVerifier`  [INFERRED]
  registry.py → contract.py
- `Registry` --uses--> `EntryPointScanner`  [INFERRED]
  registry.py → entry_point.py
- `NeutralityCheck` --uses--> `ContentDigest`  [INFERRED]
  source/neutral/check.py → source/digest/digest.py
- `PackSource` --uses--> `ContentDigest`  [INFERRED]
  source/source.py → source/digest/digest.py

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

- **Why does `PackSource` connect `PackSource` to `source.py`, `Registry`, `PackStore`, `PackRepository`, `EntryPointScanner`, `PackLockFile`, `TagSignature`, `NeutralityCheck`, `ContentDigest`?**
  _High betweenness centrality (0.506) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `PackSource` (e.g. with `Registry` and `ContentDigest`) actually correct?**
  _`PackSource` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `source.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07138047138047138 - nodes in this community are weakly interconnected._
- **Why does `Registry` connect `Registry` to `source.py`, `ContractVerifier`, `EntryPointScanner`, `PackSource`?**
  _High betweenness centrality (0.233) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Registry` (e.g. with `ContractVerifier` and `EntryPointScanner`) actually correct?**
  _`Registry` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `PackSource` be split into smaller, more focused modules?**
  _Cohesion score 0.09103840682788052 - nodes in this community are weakly interconnected._
- **Why does `PackStore` connect `PackStore` to `source.py`, `PackSource`, `ContentDigest`?**
  _High betweenness centrality (0.114) - this node is a cross-community bridge._