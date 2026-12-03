"""A graph drawn on a laptop is the one CI draws: the maths run one code on every x86-64 machine (TKT-29).

NumPy and OpenBLAS pick their kernels from the CPU, and OpenBLAS its threads from the core count: the ``backend``
graph, drawn on a laptop, was another picture on a GitHub runner.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest

from bootstrap_harness.docs.graph_drawer import GraphDrawer
from tests.harness.docs.helpers import repository, sources

DISPATCH = "from numpy._core._multiarray_umath import __cpu_dispatch__ as features; print(' '.join(sorted(features)))"


class TestGraphDrawerEnvironment:
    @pytest.mark.parametrize("machine", ["x86_64", "AMD64"])
    def test_on_x86_64_numpy_and_openblas_draw_with_their_baseline_kernels_on_one_thread(
        self, tmp_path: Path, machine: str
    ) -> None:
        drawer = GraphDrawer(sources(repository(tmp_path / "root", {})))
        env = drawer.environment(tmp_path / "matplotlib", machine)
        assert env["NPY_DISABLE_CPU_FEATURES"] == GraphDrawer.NUMPY_DISPATCH
        assert (env["OPENBLAS_CORETYPE"], env["OPENBLAS_NUM_THREADS"]) == ("Nehalem", "1")
        assert env["MPLCONFIGDIR"] == str(tmp_path / "matplotlib")

    def test_on_another_architecture_the_maths_are_left_alone_and_the_drawer_warns(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        drawer = GraphDrawer(sources(repository(tmp_path / "root", {})))
        env = drawer.environment(tmp_path / "matplotlib", "arm64")
        assert all(env.get(name) == os.environ.get(name) for name in GraphDrawer.PINNED_MATHS)
        assert "may differ from the one CI draws" in caplog.text

    def test_the_features_turned_off_are_every_one_the_pinned_numpy_dispatches(self) -> None:
        result = subprocess.run(
            [
                "uv",
                "run",
                "--quiet",
                "--offline",
                "--no-project",
                "--isolated",
                "--with",
                GraphDrawer.NUMPY,
                "python",
                "-c",
                DISPATCH,
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            pytest.skip(f"{GraphDrawer.NUMPY} is not in uv's cache: {result.stderr.strip()[-200:]}")
        assert result.stdout.split() == sorted(GraphDrawer.NUMPY_DISPATCH.split())
