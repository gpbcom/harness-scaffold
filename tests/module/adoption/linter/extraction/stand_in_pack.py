from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Sequence, Tuple

# First-party imports
from hscaffold.extension.pack.generic.generic import GenericPack
from hscaffold.model.extension.pack.exception import (
    SELanguagePackSettingsUnreadableError,
    SELanguagePackSettingsUnsupportedError,
)
from hscaffold.model.extension.pack.settings.setting import PackSetting


class StandInPack(GenericPack):
    """A language pack for a made-up tool, whose files hold one setting per line."""

    ID: ClassVar[str] = "newtool"
    NAME: ClassVar[str] = "Newtool"
    PATTERN: ClassVar[str] = "newtool.toml"
    COMMAND: ClassVar[str] = "newtool check"

    def __init__(self, unsupported: Sequence[str] = (), unreadable: Sequence[Tuple[str, str]] = ()) -> None:
        super().__init__()
        self.unsupported = list(unsupported)
        self.unreadable = dict(unreadable)

    ############################
    # Publicly Exposed Methods #
    ############################

    def config_files(self) -> List[str]:
        return [self.PATTERN]

    def read_settings(self, file: Path) -> List[PackSetting]:
        if file.name in self.unsupported:
            raise SELanguagePackSettingsUnsupportedError(
                self.ID, f"The pack has no reader for {file.name}.", "Add a reader to the pack."
            )
        if file.name in self.unreadable:
            raise SELanguagePackSettingsUnreadableError(
                self.ID, f"{file.name} line 2: {self.unreadable[file.name]}", "Fix the file."
            )
        settings = []
        for number, text in enumerate(file.read_text(encoding="utf-8").splitlines(), start=1):
            if text.strip():
                settings.append(
                    PackSetting(
                        statement=text.strip(),
                        file=file.name,
                        line=number,
                        command=self.COMMAND,
                        key=text.split("=")[0].strip(),
                        tool="newtool",
                    )
                )
        return settings
