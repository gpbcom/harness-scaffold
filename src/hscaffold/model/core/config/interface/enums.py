from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class InterfaceEngine(StrEnum):
    """The engines that can show the screens of a graphical interface.

    Attributes:
        BROWSER: A web browser.
        ELECTRON: An Electron shell.
        NATIVE: A native toolkit.
        TAURI: A Tauri shell.
    """

    BROWSER = "browser"
    ELECTRON = "electron"
    NATIVE = "native"
    TAURI = "tauri"


@unique
class InterfaceKind(StrEnum):
    """The kinds of graphical interface harness.yaml can declare.

    Attributes:
        DESKTOP: A desktop application.
        MOBILE: A mobile application.
        WEB: A web application.
    """

    DESKTOP = "desktop"
    MOBILE = "mobile"
    WEB = "web"
