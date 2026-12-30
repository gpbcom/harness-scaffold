from __future__ import annotations

import asyncio
import hashlib
import re
from pathlib import Path
from typing import Callable, Dict, List

import psutil
import pytest

from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureRefusedError,
    SECaptureStateNotReachedError,
    SECaptureTargetUnreachableError,
    SECaptureUnavailableError,
    SECaptureUnsupportedInterfaceError,
)
from hscaffold.model.module.spec.capture.enums import CaptureFeature, CaptureOrigin
from tests.contract.capture.contract import CaptureContract


class TestCaptureContract:
    def test_capabilities_hold_only_known_values_and_an_unlisted_one_is_refused(
        self, driver: Callable[..., Capture], contract: CaptureContract, pages: Dict[str, str], tmp_path: Path
    ) -> None:
        capture = driver()
        capabilities = capture.capabilities()
        assert capabilities.version_major == Capture.VERSION_MAJOR
        assert set(capabilities.kinds) <= set(InterfaceKind)
        assert set(capabilities.engines) <= set(InterfaceEngine)
        assert set(capabilities.origins) <= set(CaptureOrigin)
        assert set(capabilities.features) <= set(CaptureFeature)
        unlisted: List[Dict[str, str]] = [
            *({"kind": kind.value} for kind in InterfaceKind if kind not in capabilities.kinds),
            *({"engine": engine.value} for engine in InterfaceEngine if engine not in capabilities.engines),
            *({"origin": origin.value} for origin in CaptureOrigin if origin not in capabilities.origins),
        ]
        assert unlisted
        for changes in unlisted:
            request = contract.request(pages["plain"], tmp_path / "unlisted.png", **changes)
            with pytest.raises(SECaptureUnsupportedInterfaceError):
                asyncio.run(capture.capture(request))

    def test_the_image_size_is_the_viewport_times_the_scale_factor(
        self, driver: Callable[..., Capture], contract: CaptureContract, pages: Dict[str, str], tmp_path: Path
    ) -> None:
        output = tmp_path / "size.png"
        request = contract.request(pages["plain"], output, device=contract.device(320, 480, 2.0))
        [result] = contract.capture(driver(), request)
        assert (result.width_px, result.height_px) == (640, 960)
        assert contract.png_size(output) == (640, 960)

    def test_two_captures_of_the_same_request_are_byte_identical_with_the_same_digest(
        self, driver: Callable[..., Capture], contract: CaptureContract, pages: Dict[str, str], tmp_path: Path
    ) -> None:
        first, second = tmp_path / "first.png", tmp_path / "second.png"
        results = contract.capture(
            driver(), contract.request(pages["plain"], first), contract.request(pages["plain"], second)
        )
        assert first.read_bytes() == second.read_bytes()
        assert [result.digest for result in results] == [f"sha256:{hashlib.sha256(first.read_bytes()).hexdigest()}"] * 2

    def test_the_light_and_the_dark_captures_differ(
        self, driver: Callable[..., Capture], contract: CaptureContract, pages: Dict[str, str], tmp_path: Path
    ) -> None:
        light, dark = tmp_path / "light.png", tmp_path / "dark.png"
        contract.capture(
            driver(),
            contract.request(pages["theme"], light, theme="light"),
            contract.request(pages["theme"], dark, theme="dark"),
        )
        assert light.read_bytes() != dark.read_bytes()

    def test_a_remote_request_is_blocked_and_listed_in_the_result(
        self, driver: Callable[..., Capture], contract: CaptureContract, pages: Dict[str, str], tmp_path: Path
    ) -> None:
        output = tmp_path / "remote.png"
        [result] = contract.capture(driver(), contract.request(pages["remote"], output))
        assert result.blocked_requests == [contract.REMOTE_URL]
        assert output.is_file()

    def test_a_missing_target_and_a_state_answering_404_are_reported_apart(
        self, driver: Callable[..., Capture], contract: CaptureContract, application: str, tmp_path: Path
    ) -> None:
        missing = contract.request(str(tmp_path / "no-such-page.html"), tmp_path / "missing.png")
        with pytest.raises(SECaptureTargetUnreachableError):
            contract.capture(driver(), missing)
        not_found = contract.request(f"{application}/no-such-state", tmp_path / "state.png", origin="application")
        with pytest.raises(SECaptureStateNotReachedError):
            contract.capture(driver(base_url=application), not_found)
        assert not list(tmp_path.rglob("*.png"))

    def test_a_page_with_real_looking_personal_data_is_refused_before_anything_is_written(
        self, driver: Callable[..., Capture], contract: CaptureContract, pages: Dict[str, str], tmp_path: Path
    ) -> None:
        output = tmp_path / "shots" / "personal.png"
        with pytest.raises(SECaptureRefusedError):
            contract.capture(driver(), contract.request(pages["personal"], output))
        assert not output.exists()
        assert not list(tmp_path.rglob("*.png"))

    def test_close_after_a_failed_initialize_raises_nothing_and_leaves_no_process(
        self, driver: Callable[..., Capture], tmp_path: Path
    ) -> None:
        capture = driver(executable=str(tmp_path / "no-such-browser"))
        before = {child.pid for child in psutil.Process().children(recursive=True)}

        async def fail_then_close() -> List[psutil.Process]:
            with pytest.raises(SECaptureUnavailableError):
                await capture.initialize()
            await capture.close()
            started = [child for child in psutil.Process().children(recursive=True) if child.pid not in before]
            _, alive = psutil.wait_procs(started, timeout=5)
            return alive

        assert asyncio.run(fail_then_close()) == []

    def test_the_result_and_the_image_hold_no_date_and_no_secret(
        self,
        driver: Callable[..., Capture],
        contract: CaptureContract,
        pages: Dict[str, str],
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setenv(contract.SECRET_VARIABLE, contract.SECRET)
        output = tmp_path / "clean.png"
        [result] = contract.capture(driver(), contract.request(pages["plain"], output))
        text = result.model_dump_json(by_alias=True)
        assert re.search(contract.DATE_PATTERN, text) is None
        assert contract.SECRET not in text
        chunks = contract.png_chunks(output)
        assert [name for name, _ in chunks if name in contract.DATED_CHUNKS] == []
        for name, payload in chunks:
            if name != "IDAT":
                assert re.search(contract.DATE_PATTERN, payload.decode("latin-1")) is None
        assert contract.SECRET.encode("utf-8") not in output.read_bytes()
