# Graph Report - codex

## Corpus Check
- 7 files · ~1,905 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 65 nodes · 73 edges · 11 communities (0 shown, 11 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- CodexOutputReader
- CodexAdapter
- CodexRuleLayout

## God Nodes (most connected - your core abstractions)
1. `CodexAdapter` - 12 edges
2. `CodexOutputReader` - 9 edges
3. `CodexRuleLayout` - 5 edges
4. `The adapter of Codex, which says what to write and where, and writes nothing…` - 1 edges
5. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
6. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
7. `List the files of the adapter, with their template and template file. Returns:…` - 1 edges
8. `List the kind, name, template id and repository-only flag of each file, from…` - 1 edges
9. `Build the command of one headless run. Args: executable (str): The resolved…` - 1 edges
10. `Give the layout of the rules of the tool. Returns: Optional[RuleLayout]: A new…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `CodexAdapter` --uses--> `CodexOutputReader`  [INFERRED]
  codex.py → output/output.py
- `CodexAdapter` --uses--> `CodexRuleLayout`  [INFERRED]
  codex.py → rule/layout.py

## Import Cycles
- None detected.

## Communities (11 total, 11 thin omitted)

## Knowledge Gaps
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CodexAdapter` connect `CodexAdapter` to `CodexOutputReader`, `codex.py`, `.__init__`, `CodexRuleLayout`, `._headless_command`?**
  _High betweenness centrality (0.699) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `CodexAdapter` (e.g. with `CodexOutputReader` and `CodexRuleLayout`) actually correct?**
  _`CodexAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Why does `CodexOutputReader` connect `CodexOutputReader` to `CodexAdapter`, `output.py`?**
  _High betweenness centrality (0.397) - this node is a cross-community bridge._
- **Why does `CodexRuleLayout` connect `CodexRuleLayout` to `CodexAdapter`, `layout.py`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._