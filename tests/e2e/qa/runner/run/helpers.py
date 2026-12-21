from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from hscaffold.model.module.qa.runner.run.input.input import RunInput
from hscaffold.model.module.qa.runner.run.record.record import RunRecord
from hscaffold.model.module.qa.runner.settings.settings import RunnerSettings
from hscaffold.module.qa.runner.export.export import SpecExport
from hscaffold.module.qa.runner.run.factory.factory import IsolatedRunFactory
from hscaffold.module.qa.runner.run.key.key import RunKey
from hscaffold.module.qa.runner.run.ledger.ledger import RunLedger
from hscaffold.module.qa.runner.run.run import IsolatedRun
from hscaffold.module.qa.runner.settings.settings import RunnerSettingsSection


def stand_in_path() -> Path:
    """Give the path of the container stand-in, written beside the tests."""
    return Path(__file__).resolve().parents[1] / "stand_in_runtime.py"


def shipped_settings() -> RunnerSettings:
    """Read the settings the engine ships with."""
    return RunnerSettingsSection().read()


def a_sample(tmp_path: Path) -> Tuple[Path, Path, Path]:
    """Write a code folder and a specification bundle, and give (specs, code, runs)."""
    code = tmp_path / "code"
    (code / "src").mkdir(parents=True)
    (code / "src" / "app.py").write_text("SECRET_LOGIC = 42\n", encoding="utf-8")
    specs = tmp_path / "docs" / "specs"
    specs.mkdir(parents=True)
    (specs / "README.md").write_text("# Specifications\n\nThe product sells things.\n", encoding="utf-8")
    (specs / "uc-01.md").write_text("# UC-01\n\nA buyer orders a thing.\n", encoding="utf-8")
    return specs, code, tmp_path / "runs"


def an_input(specs: Path, changes: Optional[Dict[str, str]] = None) -> RunInput:
    """Build a run input whose checksum is the one of the specification bundle."""
    data: Dict[str, str] = {
        "release": "1.4",
        "build": "build-100",
        "spec-checksum": SpecExport(shipped_settings().code_extensions).checksum(specs),
        "fleet-version": "fleet-1",
        "seed": "seed-1",
    }
    data.update(changes or {})
    return RunInput.model_validate(data)


def a_run(
    tmp_path: Path,
    run_input: Optional[RunInput] = None,
    contract: Optional[str] = "http://127.0.0.1:9/contract",
    force: bool = False,
    runtime: Optional[List[str]] = None,
    use_stand_in: bool = True,
) -> IsolatedRun:
    """Build an isolated run of the sample project, through its factory."""
    specs, code, runs = a_sample(tmp_path) if not (tmp_path / "code").exists() else _paths(tmp_path)
    command = runtime if runtime is not None else ([sys.executable, str(stand_in_path())] if use_stand_in else None)
    return IsolatedRunFactory(
        run_input=run_input if run_input else an_input(specs),
        specs=specs,
        code=code,
        runs=runs,
        target="http://127.0.0.1:9",
        settings=shipped_settings(),
        runtime=command,
        contract=contract,
        force=force,
    ).create()


def _paths(tmp_path: Path) -> Tuple[Path, Path, Path]:
    """Give the sample's (specs, code, runs) paths."""
    return tmp_path / "docs" / "specs", tmp_path / "code", tmp_path / "runs"


def run_folder(tmp_path: Path, record: RunRecord) -> Path:
    """Give the folder of a run."""
    return _paths(tmp_path)[2] / record.run_id


def stored_record(tmp_path: Path, run_input: RunInput) -> Optional[RunRecord]:
    """Read the latest stored record of an input's run key."""
    return RunLedger(_paths(tmp_path)[2]).latest(RunKey().compute(run_input))


def execute(run: IsolatedRun) -> IsolatedRun:
    """Run an isolated run to its end and give it back."""
    asyncio.run(run.execute())
    return run


def run_folders(tmp_path: Path) -> List[Path]:
    """List the run folders of the sample's runs folder."""
    runs = _paths(tmp_path)[2]
    return sorted(path for path in runs.iterdir() if path.is_dir()) if runs.exists() else []
