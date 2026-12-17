# Graph Report - catalog

## Corpus Check
- 9 files · ~1,130 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 113 nodes · 120 edges · 11 communities (6 shown, 5 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ProviderCatalogFile
- anthropic.yaml
- openai.yaml
- catalog_errors.py
- models
- google.yaml
- models

## God Nodes (most connected - your core abstractions)
1. `ProviderCatalogFile` - 9 edges
2. `SECatalogError` - 7 edges
3. `models` - 6 edges
4. `models` - 6 edges
5. `models` - 6 edges
6. `models` - 6 edges
7. `tiers` - 4 edges
8. `reasoning` - 4 edges
9. `tiers` - 4 edges
10. `tiers` - 4 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (11 total, 5 thin omitted)

### Community 1 - "anthropic.yaml"
Cohesion: 0.11
Nodes (17): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, reasoning (+9 more)

### Community 2 - "openai.yaml"
Cohesion: 0.11
Nodes (17): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, reasoning (+9 more)

### Community 3 - "catalog_errors.py"
Cohesion: 0.17
Nodes (5): SECatalogError, SECatalogInvalid, SECatalogMissing, SECatalogUnparsable, SECatalogUnreadable

### Community 4 - "models"
Cohesion: 0.15
Nodes (12): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, tiers (+4 more)

### Community 5 - "google.yaml"
Cohesion: 0.17
Nodes (11): provider, reasoning, high, reasoning-kind, low, medium, tiers, light (+3 more)

### Community 7 - "models"
Cohesion: 0.33
Nodes (6): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit

## Knowledge Gaps
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProviderCatalogFile` connect `ProviderCatalogFile` to `provider.py`?**
  _High betweenness centrality (0.080) - this node is a cross-community bridge._
- **Should `anthropic.yaml` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Should `openai.yaml` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._