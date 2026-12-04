# Graph Report - commands

## Corpus Check
- 3 files · ~460 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 36 nodes · 38 edges · 7 communities (0 shown, 7 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- HscaffoldCommand
- PackageVersion

## God Nodes (most connected - your core abstractions)
1. `HscaffoldCommand` - 7 edges
2. `PackageVersion` - 6 edges
3. `Root command class of ``hscaffold``, with its Typer application and the…` - 1 edges
4. `Create the command. Args: version (Optional[PackageVersion]): Reader of the…` - 1 edges
5. `Run the root callback, which handles ``--version``. Args: ctx (typer.Context):…` - 1 edges
6. `Build the Typer application. Returns: typer.Typer: The application, with no…` - 1 edges
7. `Run the command line, as the console script does. Notes: - Logs go to stderr at…` - 1 edges
8. `Read the installed version of harness-scaffold. Attributes: DISTRIBUTION (str):…` - 1 edges
9. `Create the reader. Args: logger (Optional[Logger]): Logger to use, a default…` - 1 edges
10. `Read the installed version of the distribution. Returns: str: The version, for…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `PackageVersion`  [INFERRED]
  hscaffold_command.py → package_version.py

## Import Cycles
- None detected.

## Communities (7 total, 7 thin omitted)

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HscaffoldCommand` connect `HscaffoldCommand` to `._root`, `hscaffold_command.py`, `PackageVersion`, `.__init__`?**
  _High betweenness centrality (0.637) - this node is a cross-community bridge._
- **Why does `PackageVersion` connect `PackageVersion` to `HscaffoldCommand`, `package_version.py`, `.__init__`?**
  _High betweenness centrality (0.360) - this node is a cross-community bridge._