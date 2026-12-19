from __future__ import annotations

import io
import re
from pathlib import Path
from typing import Callable, ClassVar, Dict, Mapping, Sequence, Tuple

import pytest
import yaml

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from tests.extension.registry.source.local_source import LocalSource


class RulePackProject:
    HARNESS: ClassVar[str] = """project:
  name: demo
languages: [python]
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  rules: true
"""
    PAGE: ClassVar[str] = '# <a id="{anchor}"></a>{id}: Title\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'

    def __init__(self, root: Path, rules: str = "") -> None:
        self.root = root
        root.mkdir(parents=True, exist_ok=True)
        self.write("harness.yaml", self.HARNESS + rules)

    def write(self, relative: str, text: str) -> Path:
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.replace("\r\n", "\n").encode("utf-8"))
        return target

    def read(self, relative: str) -> str:
        return (self.root / relative).read_bytes().decode("utf-8")

    def exists(self, relative: str) -> bool:
        return (self.root / relative).exists()

    def snapshot(self) -> Dict[str, bytes]:
        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted(self.root.rglob("*"))
            if path.is_file()
        }

    def console(self, answers: Sequence[str] = (), attended: bool = False) -> Tuple[TerminalConsole, io.StringIO]:
        stream = io.StringIO()
        stdin = io.StringIO("".join(f"{answer}\n" for answer in answers))
        if attended:
            stream.isatty = lambda: True  # type: ignore[method-assign]
            stdin.isatty = lambda: True  # type: ignore[method-assign]
        probe = ModeProbe(
            environment={"NO_COLOR": "1", "COLUMNS": "200"},
            stdout=stream,
            stdin=stdin,
            non_interactive=not attended,
        )
        return TerminalConsole(probe=probe), stream

    @staticmethod
    def trust(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]:
        keys = tmp_path / "keys"
        lines = [
            "[user]",
            f"\tname = {LocalSource.NAME}",
            f"\temail = {LocalSource.EMAIL}",
            "[init]",
            "\tdefaultBranch = main",
            "[commit]",
            "\tgpgsign = false",
            "[tag]",
            "\tgpgsign = false",
        ]
        if LocalSource.available():
            LocalSource.make_keys(keys)
            signers = tmp_path / "allowed-signers"
            public = (keys / f"{LocalSource.TRUSTED}.pub").read_text(encoding="utf-8").strip()
            signers.write_bytes(f'* namespaces="git" {public}\n'.encode())
            lines += ["[gpg]", "\tformat = ssh", '[gpg "ssh"]', f"\tallowedSignersFile = {signers.as_posix()}"]
        configuration = tmp_path / "gitconfig"
        configuration.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(configuration))
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")

        def build(name: str) -> LocalSource:
            return LocalSource(tmp_path / "sources" / name)

        return build

    @staticmethod
    def fill(
        source: LocalSource,
        words: Mapping[str, str],
        name: str = "team-rules",
        engine: str = ">=0.0.0",
        unproved: Sequence[str] = (),
    ) -> LocalSource:
        source.with_manifest("rule", name, engine)
        lines = "".join(
            f'- <a id="{rule_id.lower()}"></a>[**{rule_id}**](pages/{rule_id}.md) **Title.** A statement.\n'
            for rule_id in words
        )
        source.with_file("index.md", "# Rules\n\n" + lines)
        for rule_id, word in words.items():
            source.with_file(f"pages/{rule_id}.md", RulePackProject.PAGE.format(anchor=rule_id.lower(), id=rule_id))
            broken = "clean text\n" if rule_id in unproved else f"text with {word} in it\n"
            data = {
                "id": rule_id,
                "examples": {"broken": f"examples/{rule_id}/broken.txt", "clean": f"examples/{rule_id}/clean.txt"},
                "enforcers": [{"kind": "pattern", "pattern": re.escape(word), "what": f"Refuses {word}."}],
            }
            source.with_file(f"pages/{rule_id}.yaml", yaml.safe_dump(data, sort_keys=False))
            source.with_file(f"examples/{rule_id}/broken.txt", broken)
            source.with_file(f"examples/{rule_id}/clean.txt", "clean text\n")
        return source
