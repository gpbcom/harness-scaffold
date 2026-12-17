from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import List, Sequence

from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template


class GeneratedProject:
    """A TypeScript project written by the pack in a folder, and the commands run in it."""

    def __init__(self, root: Path, toolchain: str) -> None:
        self.root = root
        self.toolchain = toolchain
        self.pack = TypeScriptPack()

    def write(self, config: HarnessConfig) -> List[str]:
        files = self.pack.toolchain_skeleton(config, ["."], self.toolchain)
        renderer = TemplateRenderer(
            [Template(id=f.template, version="1", path=self.pack.templates_folder() / f.template) for f in files]
        )
        for file in files:
            text = renderer.render(file.template, config).text
            target = self.root / file.target_path
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(target, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
        return [file.target_path for file in files]

    def command(self, name: str) -> List[str]:
        for command in self.pack.commands(self.toolchain):
            if command.name == name:
                return list(command.arguments)
        raise KeyError(name)

    def run(self, arguments: Sequence[str], timeout_s: int) -> subprocess.CompletedProcess[str]:
        program = shutil.which(arguments[0]) or arguments[0]
        return subprocess.run(
            [program, *arguments[1:]],
            cwd=self.root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
        )
