# Graph Report - registry

## Corpus Check
- 6 files · ~1,894 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 82 nodes · 122 edges · 11 communities (1 shown, 10 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- EntryPointScanner
- registry_errors.py
- ContractVerifier
- Registry

## God Nodes (most connected - your core abstractions)
1. `Registry` - 15 edges
2. `ContractVerifier` - 8 edges
3. `EntryPointScanner` - 7 edges
4. `SERegistryError` - 7 edges
5. `SERegistryContractError` - 3 edges
6. `SERegistryDuplicateNameError` - 3 edges
7. `SERegistryImportError` - 3 edges
8. `SERegistryUnknownNameError` - 3 edges
9. `Checker of a loaded pack or adapter class against the contract of its kind.…` - 1 edges
10. `Create the verifier. Args: logger (Optional[Logger]): Logger to use, a default…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `Registry` --uses--> `ContractVerifier`  [INFERRED]
  registry.py → contract_verifier.py
- `Registry` --uses--> `EntryPointScanner`  [INFERRED]
  registry.py → entry_point_scanner.py

## Import Cycles
- None detected.

## Communities (11 total, 10 thin omitted)

### Community 1 - "registry_errors.py"
Cohesion: 0.17
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

## Knowledge Gaps
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Registry` connect `Registry` to `EntryPointScanner`, `ContractVerifier`, `registry.py`, `._verified`, `._read`, `RegistryKind`, `.get`?**
  _High betweenness centrality (0.496) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Registry` (e.g. with `ContractVerifier` and `EntryPointScanner`) actually correct?**
  _`Registry` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `EntryPointScanner` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
- **Why does `ContractVerifier` connect `ContractVerifier` to `EntryPointScanner`, `registry.py`, `Registry`?**
  _High betweenness centrality (0.273) - this node is a cross-community bridge._
- **Why does `EntryPointScanner` connect `EntryPointScanner` to `registry.py`, `Registry`?**
  _High betweenness centrality (0.256) - this node is a cross-community bridge._