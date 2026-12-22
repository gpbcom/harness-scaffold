from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def no_personal_settings_folder(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the personal settings of the machine out of every test of the Team section."""
    for name in ("XDG_CONFIG_HOME", "APPDATA"):
        monkeypatch.delenv(name, raising=False)
