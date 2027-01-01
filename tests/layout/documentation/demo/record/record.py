from __future__ import annotations

# Standard library imports
import os
import re
import shlex
from importlib.metadata import version
from pathlib import Path
from typing import ClassVar, List, Mapping

# First-party imports
from tests.layout.documentation.demo.record.entry import RecordEntry
from tests.layout.documentation.demo.storyboard.scene import Scene
from tests.layout.documentation.demo.storyboard.storyboard import Storyboard
from tests.layout.documentation.manual.mask.mask import OutputMask
from tests.layout.documentation.manual.sandbox.sandbox import ManualSandbox


class TextRecord:
    """The text record of the screencast: what each scene shows, with the output of its command (REQ-T11-09).

    Attributes:
        RECORD (str): The committed record, from the root of the repository.
        RENDER_VARIABLE (str): The variable naming the folder a render writes to.
        ENVIRONMENT_FILE (str): The file of that folder holding the environment of the sample.
        SAMPLE_FOLDER (str): The folder of that folder holding the sample.
        AGAIN (str): What to do when the record differs from the committed one.
        HEADER (str): The pattern of the first line of an entry.
        storyboard (Storyboard): The script of the screencast.
    """

    RECORD: ClassVar[str] = "assets/demo/hscaffold-demo.txt"
    RENDER_VARIABLE: ClassVar[str] = "HSCAFFOLD_DEMO_RENDER"
    ENVIRONMENT_FILE: ClassVar[str] = "sample.env"
    SAMPLE_FOLDER: ClassVar[str] = "sample"
    AGAIN: ClassVar[str] = (
        "The text record differs from assets/demo/hscaffold-demo.txt: "
        "render the video again with bash packaging/demo/render.sh --update."
    )
    HEADER: ClassVar[str] = r"== \d{2} (\S+) (card|terminal) =="

    def __init__(self, storyboard: Storyboard) -> None:
        self.storyboard = storyboard

    ############################
    # Internal Helpers Methods #
    ############################

    def _entry(self, number: int, scene: Scene, outputs: Mapping[str, str]) -> str:
        """Write the entry of one scene.

        Args:
            number (int): The position of the scene, counted from 1.
            scene (Scene): The scene.
            outputs (Mapping[str, str]): The masked output of each terminal scene, by scene id.

        Returns:
            str: The lines of the entry, with no final newline.
        """
        lines = [f"== {number:02d} {scene.id} {scene.kind} =="]
        lines += [f"caption: {line}" for line in scene.caption]
        if scene.kind == "card":
            lines.append(f"card: {scene.card}")
        else:
            lines.append(f"$ {scene.command}")
            if outputs[scene.id]:
                lines.append(outputs[scene.id])
        return "\n".join(lines)

    ############################
    # Publicly Exposed Methods #
    ############################

    def text(self, outputs: Mapping[str, str]) -> str:
        """Write the record.

        Args:
            outputs (Mapping[str, str]): The masked output of each terminal scene, by scene id.

        Returns:
            str: One entry per scene in storyboard order, separated by an empty line.
        """
        entries = [self._entry(number, scene, outputs) for number, scene in enumerate(self.storyboard.scenes, 1)]
        return "\n\n".join(entries) + "\n"

    def record(self, base: Path) -> str:
        """Run the terminal scenes in one new sample project and write the record of what they print.

        Args:
            base (Path): The folder the sample project and its home folder are made in.

        Returns:
            str: The record, with the volatile parts of each output masked.
        """
        sandbox = ManualSandbox(base).create()
        mask = OutputMask(sandbox.root, sandbox.home, version("harness-scaffold"))
        outputs = {
            scene.id: mask.mask(sandbox.run(shlex.split(scene.command or "")[1:]).output())
            for scene in self.storyboard.terminal_scenes()
        }
        return self.text(outputs)

    def environment_file(self, sandbox: ManualSandbox) -> str:
        """Write the environment of the sample as shell ``export`` lines, for the renderer.

        Args:
            sandbox (ManualSandbox): The sample project.

        Returns:
            str: One line per variable, sorted by name, the console script's folder first on ``PATH``.
        """
        environment = sandbox.environment()
        environment["PATH"] = f"{Path(sandbox.script()).parent}{os.pathsep}{environment['PATH']}"
        return "".join(f"export {name}={shlex.quote(value)}\n" for name, value in sorted(environment.items()))

    @staticmethod
    def parse(text: str) -> List[RecordEntry]:
        """Read a record back.

        Args:
            text (str): The record.

        Returns:
            List[RecordEntry]: The entries, in file order.

        Raises:
            ValueError: If a header or the lines of an entry are not in the format of the record.

        Notes:
            - A line between ``==`` marks is a header only at the start of the text or after an empty line, so an
              output may hold such a line anywhere else.
        """
        lines = text.removesuffix("\n").split("\n")
        starts = [0] + [
            index
            for index in range(1, len(lines))
            if not lines[index - 1] and lines[index].startswith("== ") and lines[index].endswith(" ==")
        ]
        ends = [start - 1 for start in starts[1:]] + [len(lines)]
        entries: List[RecordEntry] = []
        for start, end in zip(starts, ends, strict=True):
            header = re.fullmatch(TextRecord.HEADER, lines[start])
            if header is None:
                raise ValueError(f"Invalid header: {lines[start]!r}. Must be == <NN> <id> <card|terminal> ==.")
            scene_id, kind = header.groups()
            body = lines[start + 1 : end]
            caption: List[str] = []
            while body and body[0].startswith("caption: "):
                caption.append(body.pop(0).removeprefix("caption: "))
            mark = "card: " if kind == "card" else "$ "
            if not body or not body[0].startswith(mark) or (kind == "card" and len(body) > 1):
                raise ValueError(f"Invalid entry of the scene {scene_id}. Must hold its {mark.strip()!r} line.")
            value = body[0].removeprefix(mark)
            entries.append(
                RecordEntry(
                    scene_id=scene_id,
                    kind=kind,
                    caption=caption,
                    command=value if kind == "terminal" else None,
                    card=value if kind == "card" else None,
                    output="\n".join(body[1:]),
                )
            )
        return entries
