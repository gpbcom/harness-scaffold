# Graph Report - claude

## Corpus Check
- 9 files · ~2,485 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 78 nodes · 87 edges · 11 communities (0 shown, 11 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ClaudeCodeOutputReader
- ClaudeCodeAdapter
- ClaudeCodeRuleLayout

## God Nodes (most connected - your core abstractions)
1. `ClaudeCodeAdapter` - 15 edges
2. `ClaudeCodeOutputReader` - 10 edges
3. `ClaudeCodeRuleLayout` - 5 edges
4. `The adapter of Claude Code, which says what to write and where, and writes…` - 1 edges
5. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
6. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
7. `List the kind, name, template id and repository-only flag of each file.…` - 1 edges
8. `List every hook command of a settings object. Args: settings (Dict[str,…` - 1 edges
9. `Build the command of one headless run. Args: executable (str): The resolved…` - 1 edges
10. `Give the layout of the rules of the tool. Returns: Optional[RuleLayout]: A new…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `ClaudeCodeAdapter` --uses--> `ClaudeCodeOutputReader`  [INFERRED]
  claude.py → output/output.py
- `ClaudeCodeAdapter` --uses--> `ClaudeCodeRuleLayout`  [INFERRED]
  claude.py → rule/layout.py

## Import Cycles
- None detected.

## Communities (11 total, 11 thin omitted)

## Knowledge Gaps
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ClaudeCodeAdapter` connect `ClaudeCodeAdapter` to `claude.py`, `ClaudeCodeOutputReader`, `.file_in_force`, `._headless_command`, `ClaudeCodeRuleLayout`?**
  _High betweenness centrality (0.730) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `ClaudeCodeAdapter` (e.g. with `ClaudeCodeOutputReader` and `ClaudeCodeRuleLayout`) actually correct?**
  _`ClaudeCodeAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `claude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12280701754385964 - nodes in this community are weakly interconnected._
- **Why does `ClaudeCodeOutputReader` connect `ClaudeCodeOutputReader` to `claude.py`, `ClaudeCodeAdapter`, `.__init__`?**
  _High betweenness centrality (0.367) - this node is a cross-community bridge._
- **Why does `ClaudeCodeRuleLayout` connect `ClaudeCodeRuleLayout` to `claude.py`, `ClaudeCodeAdapter`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._