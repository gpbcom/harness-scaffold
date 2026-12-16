# Graph Report - credential

## Corpus Check
- 4 files · ~1,545 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 66 nodes · 92 edges · 10 communities (1 shown, 9 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- credential_errors.py
- CredentialStore

## God Nodes (most connected - your core abstractions)
1. `CredentialStore` - 14 edges
2. `SECredentialError` - 6 edges
3. `SECredentialKeyringError` - 4 edges
4. `SECredentialMissingError` - 4 edges
5. `SECredentialEmptyError` - 3 edges
6. `SECredentialUnusableError` - 3 edges
7. `Base class for every error raised while reading, storing or removing a…` - 1 edges
8. `Raised when an empty or whitespace-only token is given to be stored.…` - 1 edges
9. `Raised when the keyring is unavailable or fails.` - 1 edges
10. `Raised when neither the variable nor the keyring holds the credential.` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (10 total, 9 thin omitted)

### Community 0 - "credential_errors.py"
Cohesion: 0.17
Nodes (5): SECredentialEmptyError, SECredentialError, SECredentialKeyringError, SECredentialMissingError, SECredentialUnusableError

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CredentialStore` connect `CredentialStore` to `store.py`, `CredentialName`, `._backend`, `.__init__`, `.read_token`, `.show_token`?**
  _High betweenness centrality (0.462) - this node is a cross-community bridge._
- **Should `store.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `SECredentialKeyringError` connect `credential_errors.py` to `CredentialName`?**
  _High betweenness centrality (0.198) - this node is a cross-community bridge._