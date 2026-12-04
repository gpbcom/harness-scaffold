# Graph Report - hscaffold

## Corpus Check
- 39 files · ~571 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 77 nodes · 46 edges · 42 communities (0 shown, 42 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- VersionFlag
- HscaffoldCommand
- PackageVersion

## God Nodes (most connected - your core abstractions)
1. `HscaffoldCommand` - 8 edges
2. `PackageVersion` - 6 edges
3. `VersionFlag` - 5 edges
4. `Root command class of ``hscaffold``, with its Typer application and the…` - 1 edges
5. `Create the command. Args: version (Optional[PackageVersion]): Reader of the…` - 1 edges
6. `Run the root callback, which handles ``--version``. Args: ctx (typer.Context):…` - 1 edges
7. `Build the Typer application. Returns: typer.Typer: The application, with no…` - 1 edges
8. `Run the command line, as the console script does.` - 1 edges
9. `Read the installed version of harness-scaffold. Attributes: DISTRIBUTION (str):…` - 1 edges
10. `Create the reader. Args: logger (Optional[Logger]): Logger to use, a default…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `VersionFlag`  [INFERRED]
  commands/hscaffold_command.py → terminal/version_flag.py
- `HscaffoldCommand` --uses--> `PackageVersion`  [INFERRED]
  commands/hscaffold_command.py → commands/package_version.py

## Import Cycles
- None detected.

## Communities (42 total, 42 thin omitted)

## Knowledge Gaps
- **42 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HscaffoldCommand` connect `HscaffoldCommand` to `hscaffold_command.py`, `VersionFlag`, `._root`, `PackageVersion`, `.application`?**
  _High betweenness centrality (0.191) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `HscaffoldCommand` (e.g. with `PackageVersion` and `VersionFlag`) actually correct?**
  _`HscaffoldCommand` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Why does `VersionFlag` connect `VersionFlag` to `hscaffold_command.py`, `HscaffoldCommand`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._
- **Why does `PackageVersion` connect `PackageVersion` to `hscaffold_command.py`, `HscaffoldCommand`?**
  _High betweenness centrality (0.090) - this node is a cross-community bridge._