# Graph Report - credentials

## Corpus Check
- 4 files · ~1,309 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 60 nodes · 81 edges · 7 communities (1 shown, 6 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- credential_errors.py
- CredentialStore

## God Nodes (most connected - your core abstractions)
1. `CredentialStore` - 13 edges
2. `SECredentialError` - 6 edges
3. `SECredentialKeyringError` - 4 edges
4. `SECredentialEmptyError` - 3 edges
5. `SECredentialMissingError` - 3 edges
6. `Base class for every error raised while reading, storing or removing a…` - 1 edges
7. `Raised when an empty or whitespace-only token is given to be stored.…` - 1 edges
8. `Raised when the keyring is unavailable or fails.` - 1 edges
9. `Raised when neither the variable nor the keyring holds the credential.` - 1 edges
10. `Reads, stores, removes and prints credential tokens, the environment first,…` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (7 total, 6 thin omitted)

### Community 1 - "credential_errors.py"
Cohesion: 0.19
Nodes (4): SECredentialEmptyError, SECredentialError, SECredentialKeyringError, SECredentialMissingError

## Knowledge Gaps
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CredentialStore` connect `CredentialStore` to `._keyring_failure`, `store.py`, `._backend`?**
  _High betweenness centrality (0.469) - this node is a cross-community bridge._
- **Why does `SECredentialKeyringError` connect `credential_errors.py` to `._keyring_failure`?**
  _High betweenness centrality (0.191) - this node is a cross-community bridge._