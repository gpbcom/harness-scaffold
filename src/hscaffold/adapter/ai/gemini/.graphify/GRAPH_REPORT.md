# Graph Report - gemini

## Corpus Check
- 8 files · ~1,264 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 53 nodes · 51 edges · 10 communities (1 shown, 9 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GeminiAdapter
- templates
- GeminiRuleLayout
- GeminiOutputReader

## God Nodes (most connected - your core abstractions)
1. `GeminiAdapter` - 9 edges
2. `templates` - 8 edges
3. `GeminiRuleLayout` - 5 edges
4. `GeminiOutputReader` - 4 edges
5. `The adapter of Gemini CLI, which says what to write and where, and writes…` - 1 edges
6. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
7. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
8. `Build the command of one headless run. Args: executable (str): The resolved…` - 1 edges
9. `Give the layout of the rules of the tool. Returns: Optional[RuleLayout]: A new…` - 1 edges
10. `Read the JSON envelope that ``gemini -p --output-format json`` prints into an…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `GeminiAdapter` --uses--> `GeminiOutputReader`  [INFERRED]
  gemini.py → output/output.py
- `GeminiAdapter` --uses--> `GeminiRuleLayout`  [INFERRED]
  gemini.py → rule/layout.py

## Import Cycles
- None detected.

## Communities (10 total, 9 thin omitted)

### Community 2 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GeminiAdapter` connect `GeminiAdapter` to `gemini.py`, `GeminiRuleLayout`, `GeminiOutputReader`, `._headless_command`, `._target_path`?**
  _High betweenness centrality (0.451) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `GeminiAdapter` (e.g. with `GeminiOutputReader` and `GeminiRuleLayout`) actually correct?**
  _`GeminiAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Why does `GeminiRuleLayout` connect `GeminiRuleLayout` to `GeminiAdapter`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Why does `GeminiOutputReader` connect `GeminiOutputReader` to `GeminiAdapter`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._