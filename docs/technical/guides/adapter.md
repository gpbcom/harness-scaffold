# Write an adapter

An adapter connects Harness-Scaffold to one outside system: a Git host, a project-management tool or an AI coding tool.
This guide walks an author from an empty Python package to an adapter that the engine finds through its registry and
that passes the contract tests of its kind, as [REQ-T11-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md)
asks. The worked example is a sample AI coding tool adapter, `SampleToolAdapter`, whose files are written out in full
below. The test of this guide extracts them, installs them and runs the contract suite on the result.

An adapter imports the engine's interfaces and nothing else of Harness-Scaffold: never another adapter or a language
pack, as [REQ-T01-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
requires.

## 1. Choose the kind

Pick the kind of system the adapter connects. Each kind has its base class, its entry-point group and its interface
page, which lists every operation the adapter may implement.

| Kind | Interface | Base class | Entry-point group |
| --- | --- | --- | --- |
| Git host | [I-T03-01](../interfaces/git-host.md) | `GitHostAdapter` | `hscaffold.git_hosts` |
| Project management | [I-T04-01](../interfaces/pm-tool.md) | `ProjectToolAdapter` | `hscaffold.pm_tools` |
| AI coding tool | [I-T05-01](../interfaces/ai-tool.md) | `AiToolAdapter` | `hscaffold.ai_tools` |

The entry-point group is the key under which the registry finds the adapter. The sample of this guide is an AI coding
tool, so it uses `hscaffold.ai_tools` and `AiToolAdapter`.

The other two kinds follow the same steps, with these differences:

- A Git host subclasses `GitHostAdapter`, found in `src/hscaffold/extension/adapter/git/host.py`. Its contract suite is
  in `tests/contract/git/host/`.
- A project-management tool subclasses `ProjectToolAdapter`, found in `src/hscaffold/extension/adapter/pm/tool.py`. Its
  contract suite is in `tests/contract/pm/`.
- Both report what they cannot do with a `Degradation` (section 5), and both list their reserved operations, which an
  agent is refused and a person performs.

## 2. Package layout

A sample adapter package has one distribution name and one import name. The distribution name is what the package index
shows, with hyphens, and the import name is the same with underscores. The code sits under `src/`:

```text
hscaffold-sample-tool/
├── pyproject.toml
└── src/
    └── hscaffold_sample_tool/
        ├── __init__.py
        ├── output.py
        └── tool.py
```

- `pyproject.toml` names the package and declares its entry point (section 3).
- The module `tool.py` holds the adapter class, and the module `output.py` the reader of its output (section 4).
- `__init__.py` re-exports the adapter, so that `from hscaffold_sample_tool import SampleToolAdapter` works.
- The repository's convention is one class per file, named after the entity it is about.

The package is written once and installed like any other Python package. The engine finds it when it is installed in the
environment the engine runs in, and it needs no change to the engine.

<!-- file: pyproject.toml -->
```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "hscaffold-sample-tool"
version = "0.1.0"
description = "A sample AI coding tool adapter for Harness-Scaffold, built by the adapter guide."
requires-python = ">=3.13"
dependencies = ["hscaffold"]

[project.entry-points."hscaffold.ai_tools"]
sample = "hscaffold_sample_tool.tool:SampleToolAdapter"
```

<!-- file: src/hscaffold_sample_tool/__init__.py -->
```python
from __future__ import annotations

# First-party imports
from hscaffold_sample_tool.tool import SampleToolAdapter

__all__ = ["SampleToolAdapter"]
```

## 3. The entry point

The entry point is the line that tells the registry where the adapter class is. It sits in `pyproject.toml`, under
`[project.entry-points."<group>"]`, as a pair of a name and a target:

- the group is `hscaffold.ai_tools`, the entry-point group of the kind chosen in section 1;
- the name is `sample`, which becomes the adapter's identifier in the registry, and matches the class's `ID`;
- the target is `hscaffold_sample_tool.tool:SampleToolAdapter`: the module, a colon, then the class.

The sample declares no other entry point. Once the package is installed, the registry lists `sample` under
`hscaffold.ai_tools`, and `Registry().get(RegistryKind.AI_TOOL, "sample")` returns the class.

## 4. The interface

The adapter implements the interface of its kind, here [I-T05-01](../interfaces/ai-tool.md). The base class
`AiToolAdapter` holds the logic every adapter shares, and the adapter declares its tool in class variables. It writes
only what its tool does differently:

- `ID`, `DISPLAY_NAME` and `EXECUTABLE` name the tool, and `CAPABILITIES` lists what the tool implements, from
  `AdapterCapability`.
- `LACKS` lists each capability the tool does not have, with the replacement the engine applies and a message. The
  base class adds the missing reasoning-levels and turn-limit lacks itself.
- `TIER_MODELS` maps each `AgentTier` to the model the tool runs. Every tier needs a model.
- `TOOL_NAMES` maps each generic `AgentTool` to the names the tool uses for it.
- `FORBIDDEN_ACTIONS` lists the actions an agent never takes, such as committing or pushing.
- `PROJECT_KINDS` lists the kinds of file the project scope holds, and `INSTRUCTION_PATHS` the instruction files the tool
  reads.
- `_target_path` and `_headless_command` are the two abstract methods. The first gives the path of each file, and the
  second builds the command that runs one headless request.
- `output_reader` turns what the tool prints into an agent output. Its class extends `AgentOutputReader`, which checks
  the exit code and parses the text.

The adapter never writes a file and never opens one: it only says what to write and where. The engine does the writing.

The reader comes first, in its own file.

<!-- file: src/hscaffold_sample_tool/output.py -->
```python
from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.output import AgentOutputReader


class SampleOutputReader(AgentOutputReader[Dict[str, JsonValue]]):
    """Read the JSON object that the sample tool prints into an agent output.

    Attributes:
        ADAPTER_ID (ClassVar[str]): ``sample``.
        DISPLAY_NAME (ClassVar[str]): ``Sample``.
        TEXT_KEY (ClassVar[str]): The key of the answer text, ``text``.

    Notes:
        - The base class checks the exit code, reads the structured result and the tokens, and never logs the output.
    """

    ADAPTER_ID: ClassVar[str] = "sample"
    DISPLAY_NAME: ClassVar[str] = "Sample"
    TEXT_KEY: ClassVar[str] = "text"

    ############################
    # Internal Helpers Methods #
    ############################

    def _parse(self, stdout: str) -> Dict[str, JsonValue]:
        """Parse the standard output as one JSON object.

        Args:
            stdout (str): The standard output of the tool.

        Returns:
            Dict[str, JsonValue]: The object.

        Raises:
            SEAdapterOutputUnreadable: When the output is not a JSON object.
        """
        return self._json_object(stdout, "The output")

    def _text(self, payload: Dict[str, JsonValue]) -> str:
        """Take the answer text out of the object.

        Args:
            payload (Dict[str, JsonValue]): The parsed output.

        Returns:
            str: The answer text.

        Raises:
            SEAdapterOutputUnreadable: When the object holds no answer text.
        """
        text = payload.get(self.TEXT_KEY)
        if not isinstance(text, str):
            self.logger.error("The %s output has no answer text.", self.DISPLAY_NAME)
            raise self._unreadable("The output has no answer text.")
        return text
```

The adapter class follows. It holds its declarations as class variables, its constructor creates the reader, and its
two abstract methods are in the banner of internal helpers.

<!-- file: src/hscaffold_sample_tool/tool.py -->
```python
from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, Optional, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec
from hscaffold_sample_tool.output import SampleOutputReader


class SampleToolAdapter(AiToolAdapter[SampleOutputReader]):
    """The adapter of a sample AI coding tool, which the adapter guide builds step by step.

    Attributes:
        ID (ClassVar[str]): ``sample``.
        DISPLAY_NAME (ClassVar[str]): ``Sample``.
        EXECUTABLE (ClassVar[str]): ``sample-ai-tool``, an executable that does not exist.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): Headless runs, the model tiers and the instructions file.
        LACKS (ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]): The capabilities the tool lacks, each with
            its replacement and its message.
        TIER_MODELS (ClassVar[Dict[AgentTier, str]]): The model of each tier.
        TOOL_NAMES (ClassVar[Dict[AgentTool, Tuple[str, ...]]]): The tool's names of the generic tools.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): The actions an agent never takes.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds the project scope holds.
        INSTRUCTION_PATHS (ClassVar[Tuple[str, ...]]): The instruction file the tool reads.
        output_reader (SampleOutputReader): The reader of the output of a headless run.
        logger (Logger): Logger of the adapter.

    Notes:
        - The sample writes no file of its own yet: ``TEMPLATES`` is empty, so ``files`` returns an empty list. A real
          adapter lists its templates there.
        - The sample's tool needs no credential, so the adapter reads none.
    """

    ID: ClassVar[str] = "sample"
    DISPLAY_NAME: ClassVar[str] = "Sample"
    EXECUTABLE: ClassVar[str] = "sample-ai-tool"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        {AdapterCapability.HEADLESS, AdapterCapability.TIERS, AdapterCapability.INSTRUCTIONS}
    )
    LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]] = (
        (
            AdapterCapability.AGENTS,
            "The agents' instructions go into the instructions file.",
            "The Sample tool has no agent files.",
        ),
        (
            AdapterCapability.SKILLS,
            "The skills' instructions go into the instructions file.",
            "The Sample tool has no skill files.",
        ),
        (
            AdapterCapability.COMMANDS,
            "The commands' instructions go into the instructions file.",
            "The Sample tool has no command files.",
        ),
        (
            AdapterCapability.HOOKS,
            "The engine runs the format and check commands at the end of each agent's run.",
            "The Sample tool has no hooks.",
        ),
        (
            AdapterCapability.PERMISSIONS,
            "The engine refuses the forbidden actions in each agent's prompt.",
            "The Sample tool has no permissions file.",
        ),
        (
            AdapterCapability.TOOL_LIMITS,
            "The engine checks the tools an agent used after its run.",
            "The Sample tool cannot limit the tools of an agent.",
        ),
        (
            AdapterCapability.STRUCTURED_OUTPUT,
            "The engine asks for the structured result in the prompt.",
            "The Sample tool has no structured output.",
        ),
        (
            AdapterCapability.SKILL_INVOCATION,
            "The person starts a command by asking for it, and the instructions file tells the tool to wait.",
            "The Sample tool has no setting that leaves a skill for the person to start.",
        ),
        (
            AdapterCapability.RATE_LIMIT_ANSWER,
            "A rate-limited run ends as a failed run, and no hold is reported from the tool.",
            "Sample does not tell a rate-limit answer. A rate-limited run ends as a failed run, "
            "and no hold is reported from the tool.",
        ),
    )
    TIER_MODELS: ClassVar[Dict[AgentTier, str]] = {
        AgentTier.STRONG: "sample-large",
        AgentTier.MID: "sample-medium",
        AgentTier.LIGHT: "sample-small",
    }
    TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]] = {
        AgentTool.READ: ("read",),
        AgentTool.SEARCH: ("search",),
        AgentTool.EDIT: ("edit",),
        AgentTool.WRITE: ("write",),
        AgentTool.SHELL: ("shell",),
    }
    FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]] = ("git-commit", "git-push")
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS,)
    INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]] = ("SAMPLE.md",)

    def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the adapter with its output reader.

        Args:
            executable (Optional[str]): The executable to run, ``EXECUTABLE`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(executable)
        self.logger = logger if logger else getLogger(__name__)
        self.output_reader = SampleOutputReader()

    ############################
    # Internal Helpers Methods #
    ############################

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        """Give the path of one file of the tool, relative to the root of the scope.

        Args:
            kind (FileKind): The kind of file.
            name (str): The name of the file.
            scope (ScopeSpec): The scope the file is for.

        Returns:
            str: The relative path, under ``.sample/``.
        """
        return f".sample/{kind.value}/{name}.md"

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        """Build the headless command that runs one request, with the prompt on the standard input.

        Args:
            executable (str): The full path of the executable.
            request (AgentRequest): The request to run.
            model (str): The model of the request's tier.

        Returns:
            HeadlessCommand: The command to run in the request's worktree.
        """
        arguments = [executable, "--model", model, "--tools", ",".join(self._tool_names(request))]
        return self._headless(arguments, request, request.prompt)
```

Two things the adapter's code does not show are left to the base class: the scopes (a project scope, as the sample
declares no global one), the lacks of reasoning levels and turn limits, and the checks of the contract. Each of these is
answered from the class variables above.

## 5. Scopes and degradations

An AI coding tool works at one or two scopes. The project scope is the repository, and the global scope is the
user's home folder, present only when the tool has one. The base class builds the `scopes` method from `PROJECT_ROOT`,
`PROJECT_KINDS`, `GLOBAL_ROOT` and `GLOBAL_KINDS`. The sample has no global root, so it declares the project scope only.
A call that names an undeclared scope is refused with `SEAdapterScopeUnsupported`, and writes nothing.

What a tool lacks is degraded and reported, never silently dropped, as
[REQ-T05-07](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
requires. Every capability of `AdapterCapability` must be in one of two places:

- `CAPABILITIES`, when the adapter implements it;
- the `lacks` method, when it does not, which returns a `Lack` with a replacement and a message.

The `capability_gaps` method lists any capability in neither place, and the contract check fails on it. A capability is never in both
places. The sample lists nine capabilities in `LACKS`, implements three, and the base class adds the reasoning-levels and
turn-limit lacks, so all fourteen are accounted for.

A Git host and a project-management tool do the same with a `Degradation` instead of a `Lack`. A `Degradation` holds the
operation the host could not do, why, and what a person does instead, and the `off` flag marks plain Git's own Off. The
`degrade()` method of `GitHostAdapter` builds one, and `reserved_operations()` lists the operations an agent is refused.
The models are in
[`git/degradation/`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/extension/adapter/git/degradation/degradation.py)
and
[`pm/degradation/`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/extension/adapter/pm/degradation/degradation.py).

## 6. Credentials in the keyring

An adapter that needs a token never keeps it in its code or its configuration. It asks the credential store for it, and
the store reads it from the environment first and then from the operating system keyring, as
[REQ-T08-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)
requires. The store is `CredentialStore`, in
[`src/hscaffold/core/credential/store.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/core/credential/store.py).

A credential's name is a value of the closed `CredentialName` set, in
[`src/hscaffold/model/core/credential/enums.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/credential/enums.py):
`bitbucket`, `github`, `gitlab`, `jira`, `linear`, `notion`, `shortcut`, `trello` and `trello-key`. The store, and the
`hscaffold credentials` command, accept only these names. An adapter cannot add a credential name of its own today, so
an adapter that needs a token uses one of these names. Whether an adapter may name its own credential is an open point,
not a rule of this guide.

To store the token of the GitHub credential, a person runs:

```bash
hscaffold credentials set github
```

The environment variable `HSCAFFOLD_GITHUB_TOKEN` overrides the keyring when it is set. The name of the variable is
`HSCAFFOLD_` and the credential's name in capitals, with its dashes turned into underscores, followed by `_TOKEN`. The
token is never logged, never written to a file and always masked, so an adapter never prints it either. The
[GitHub adapter](../adapters/github.md) reads its token the same way.

## 7. Contract tests

Each kind has a contract suite that every adapter of the kind passes, first-party and third-party alike. The AI coding
tool suite is `AiAdapterContract`, in `tests/contract/ai/contract.py`, and `tests/contract/ai/test_contract.py` runs
each of its checks on every registered adapter. The Git host suite is in `tests/contract/git/host/`, and the
project-management suite in `tests/contract/pm/`.

The checks cover the scopes and their target paths, the refusal of an undeclared scope, the global scope, the
capabilities, the headless command of every tier, a missing executable, the instruction files, the forbidden actions and
the version of the interface. A new adapter is picked up by the parametrised tests as soon as it is registered, so no
test needs a change.

To run the AI coding tool suite, from the root of the repository:

```bash
uv run pytest tests/contract/ai -n 2
```

Run one adapter's checks by its class name, with `-k`, as the test of this guide does for `SampleToolAdapter`.

## 8. Publish the adapter

To publish the adapter, build it and upload it to PyPI, the Python package index. The package name is the distribution
name in `pyproject.toml`, here `hscaffold-sample-tool`. Build the distribution with `uv build`, then upload it with
`uv publish`. A person installs the package beside Harness-Scaffold, and the registry finds the adapter through its entry
point, with no change to the engine.

Proposing the adapter for the first-party set is **Proposed**, and its process is not yet settled. Until it is, open an
issue on `gpbcom/harness-scaffold` with the PyPI link and the result of the contract suite of section 7.

The sample runs on the systems of the [platforms specification](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/05-non-functional/platforms.md),
as far as its code goes: it uses only the standard library, Pydantic and the engine's interfaces.
