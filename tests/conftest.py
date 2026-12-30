from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def _private_log_folder(tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch) -> None:
    folder = tmp_path_factory.mktemp("log-state")
    monkeypatch.setenv("XDG_STATE_HOME", str(folder))
    monkeypatch.setenv("LOCALAPPDATA", str(folder))
    # A pytest a test starts writes beside its logs, and the harness's sweep of pytest's folders (L-204) looks there.
    monkeypatch.setenv("PYTEST_DEBUG_TEMPROOT", str(folder))
