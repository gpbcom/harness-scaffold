# Coding rules

The engine's code follows the source project's `AGENT.md`, with the differences of its own section, which win where the two
differ. The whole file is [AGENT.md](https://github.com/gpbcom/harness-scaffold/blob/develop/AGENT.md). This page
summarises the rules that the code of `src/hscaffold/` follows, and names the tests that enforce them. The specification
is [REQ-T01-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md),
and the decision is D21.

## The layers

The code is cut into six layers (D54). Each layer uses only the layers below it, in this order: `command`, `module`,
`engine`, `extension`, `core` and `model`. The layers are described in [the architecture](architecture.md) and laid out
in [the repository layout](layout.md).

```mermaid
flowchart TD
    command --> module --> engine --> extension --> core --> model
```

## The command line

The engine is a command line, which the project the engine was extracted from does not have, so these rules replace the source project's:

- Typer is imported only in `src/hscaffold/command/`. `argparse`, `optparse` and `getopt` are never imported.
- A command class holds no logic: no branch, loop, `try`, `with` or comprehension. It calls a module.
- Nothing reads `sys.argv`, except Typer's entry. The console script of `pyproject.toml` points to a static method of
  `command/`.

## Models and data names

- Models are Pydantic models, never dataclasses (D37). They sit in `model/<layer>/<folder>/<entity>/`, with their enums
  and exceptions, and import only `hscaffold.model` and `hscaffold.core.exception`. They never log. No `@classmethod`
  appears in `src/`.
- Enum values, the keys of the files the engine reads or writes, and the names of files that are not Python are
  kebab-case, such as `ai-tool` (D38). Python names keep snake_case.
- YAML lives only in `src/hscaffold/conf/`, with one section of `app.yaml` per catalogue. Markdown lives there only in
  `conf/templates/<owner>/`, except `README.md`.
- A pack or an adapter imports the engine's interfaces, never another pack or adapter.

## One class and one file per entity

- One class per file, and one file per entity. A folder that holds several operations on one entity has one class for
  them, such as `HarnessConfigFile`, which reads and writes `harness.yaml`.
- A feature folder is the first folder below its layer, such as `core/config/`. A folder below it is an entity, and its
  parts are in sub-folders. A folder is one singular word, and several words nest, such as `git/host`.
- A Python file never starts with the name of a folder it sits in, nor its singular: `spec/init.py`, never
  `spec_init.py`. A file named like its entity, such as `folder/folder.py`, is fine.
- Enums of a folder share its `enums.py`, and the roots `SEException`, `SEError` and `SEInvalidModelException` sit in
  `core/exception/base_exceptions.py` only.

## Loggers

- A class that logs stores its own logger, `self.logger = logger if logger else getLogger(__name__)`, and never passes it
  to `super().__init__`.
- Logs use lazy arguments, never an f-string.
- Exceptions start with `SE`. A caught exception is named `error`, and a validator's input `value`.

## Exceptions and messages

- Each raise logs at `ERROR` just before it.
- A message with two or more sentences has one sentence per source line, and its first line ends with `# noqa: E501`.

## The convention tests

The rules above are checked by the convention tests of
[`tests/convention/`](https://github.com/gpbcom/harness-scaffold/tree/develop/tests/convention). Each rule has a scanner
that reads every file of `src/hscaffold/` and `tests/`, and a broken fixture that the scanner must fail exactly once,
naming the file. A new package is covered without any change to the tests. Run them with:

```bash
uv run pytest tests/convention -n 2
```

Some rules are kept by review, because no test can judge them: a `_key` field holds no secret, data goes in YAML
catalogues, and classes that share a public method name share a base class.

## Notes

- Several rules of `AGENT.md` are dormant here, because they describe the source project's services, front ends and images, and
  do not apply to this repository.
