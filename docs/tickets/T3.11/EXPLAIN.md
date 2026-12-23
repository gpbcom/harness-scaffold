# 🎫 T3.11: Screenshots of the mock-ups per device and theme

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold spec gui screenshots` takes one PNG of every mock-up state, for each device of the project and each theme, in a headless browser.
- A screenshot is redrawn only when its sources changed: each one is recorded with a digest of its sources in `gui-manifest.json`, and a fresh one is kept.
- The capture interface of I-T12-01 and its first implementation, the headless browser, are in the specs module, with the settings that fix the clock, locale and time zone.
- A native desktop interface is reported as not captured, and a refused or failed capture is reported without leaving a partial file.

## 🏗️ How it works

1. **The command:** `hscaffold spec gui screenshots` is registered in the `gui` group beside `mockups`, in [`src/hscaffold/command/spec/mockups.py:76-79`](../../../src/hscaffold/command/spec/mockups.py#L76-L79). Its method [`screenshots`](../../../src/hscaffold/command/spec/gui/screenshots.py#L74) only passes the options to the module.
2. **The settings:** `gui.capture` (clock, locale, time zone, timeout) is read by [`src/hscaffold/model/core/config/interface/capture/config.py:47`](../../../src/hscaffold/model/core/config/interface/capture/config.py#L47) and hung on the `gui` section at [`src/hscaffold/model/core/config/interface/gui/config.py:50`](../../../src/hscaffold/model/core/config/interface/gui/config.py#L50). A new `engine` key on an interface is validated at [`src/hscaffold/model/core/config/interface/config.py:228`](../../../src/hscaffold/model/core/config/interface/config.py#L228).
3. **The flow starts:** `SpecScreenshots.screenshots` returns early when no graphical interface is declared, then checks that a browser can be launched, in [`src/hscaffold/module/spec/screenshot/screenshot.py:414`](../../../src/hscaffold/module/spec/screenshot/screenshot.py#L414).
4. **The targets:** `screenshot_targets` reuses the mock-up paths and filters of the mock-up flow and pairs each with its interface and device, in [`screenshot.py:364`](../../../src/hscaffold/module/spec/screenshot/screenshot.py#L364). A missing mock-up is a problem that ends with `MISSING_SUFFIX` ([`screenshot.py:69`](../../../src/hscaffold/module/spec/screenshot/screenshot.py#L69)), which sets the exit code.
5. **Freshness:** the digest of the mock-up bytes, the device, the theme and the clock, locale and time zone is computed in [`src/hscaffold/module/spec/screenshot/source/source.py:38`](../../../src/hscaffold/module/spec/screenshot/source/source.py#L38) and compared with the manifest read at [`src/hscaffold/module/spec/screenshot/manifest/manifest.py:53`](../../../src/hscaffold/module/spec/screenshot/manifest/manifest.py#L53). A fresh target is `kept`, a native one `not captured`, the rest become capture requests.
6. **The capture:** `Capture.run` gathers one attempt per request under a semaphore of `limit` places, in [`src/hscaffold/module/spec/capture/capture.py:103`](../../../src/hscaffold/module/spec/capture/capture.py#L103). `_attempt` keeps a `SECaptureError` as the outcome of its request and lets `SECaptureUnavailableError` end the run ([`capture.py:53`](../../../src/hscaffold/module/spec/capture/capture.py#L53)).
7. **One page:** `BrowserCapture.capture` opens a new context, blocks every non-local request, fixes the clock, seeds `Math.random`, shoots the page and reads back the PNG size and digest, in [`src/hscaffold/module/spec/capture/browser/browser.py:336`](../../../src/hscaffold/module/spec/capture/browser/browser.py#L336). The blocking is [`browser.py:212`](../../../src/hscaffold/module/spec/capture/browser/browser.py#L212) and the seed script [`browser.py:75`](../../../src/hscaffold/module/spec/capture/browser/browser.py#L75).
8. **Publish:** `_settle` publishes the staging file or discards it, by outcome, in [`screenshot.py:286`](../../../src/hscaffold/module/spec/screenshot/screenshot.py#L286). `ScreenshotFile.publish` moves it with `os.replace` unless the bytes are unchanged, in [`src/hscaffold/module/spec/screenshot/file/file.py:46`](../../../src/hscaffold/module/spec/screenshot/file/file.py#L46).
9. **The manifest:** when an entry was published, `ScreenshotManifest.with_entries` merges it by path and re-validates ([`src/hscaffold/model/module/spec/screenshot/manifest/manifest.py:105`](../../../src/hscaffold/model/module/spec/screenshot/manifest/manifest.py#L105)), and `ScreenshotManifestFile.write` writes it through a temporary file ([`manifest.py:93`](../../../src/hscaffold/module/spec/screenshot/manifest/manifest.py#L93)).
10. **The report:** `ScreenshotReport.write_screenshots` prints the text or JSON report ([`src/hscaffold/module/spec/screenshot/report/report.py:91`](../../../src/hscaffold/module/spec/screenshot/report/report.py#L91)), and the exit code is 1 when a capture failed or a mock-up is missing.

```mermaid
sequenceDiagram
    participant C as SpecScreenshotsCommand
    participant S as SpecScreenshots
    participant M as ScreenshotManifestFile
    participant K as Capture (BrowserCapture)
    participant F as ScreenshotFile
    C->>S: screenshots()
    S->>M: read manifest, digest of sources
    S->>K: run(requests), limit at once
    K-->>S: results or SECaptureError
    S->>F: publish or discard staging file
    S->>M: write manifest if an entry was published
    S-->>C: exit code and report
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [38-42](../../../src/hscaffold/command/README.md#L38), [264-266](../../../src/hscaffold/command/README.md#L264), [603-615](../../../src/hscaffold/command/README.md#L603), [772](../../../src/hscaffold/command/README.md#L772), [850-852](../../../src/hscaffold/command/README.md#L850), [1093-1101](../../../src/hscaffold/command/README.md#L1093) | +34 | −3 |
| [`src/hscaffold/command/spec/gui/__init__.py`](../../../src/hscaffold/command/spec/gui/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/command/spec/gui/screenshots.py`](../../../src/hscaffold/command/spec/gui/screenshots.py) | Added | [1-108](../../../src/hscaffold/command/spec/gui/screenshots.py#L1) | +108 | −0 |
| [`src/hscaffold/command/spec/mockups.py`](../../../src/hscaffold/command/spec/mockups.py) | Modified | [12](../../../src/hscaffold/command/spec/mockups.py#L12), [37](../../../src/hscaffold/command/spec/mockups.py#L37), [71](../../../src/hscaffold/command/spec/mockups.py#L71), [78](../../../src/hscaffold/command/spec/mockups.py#L78) | +4 | −2 |
| [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) | Modified | [46](../../../src/hscaffold/model/core/config/README.md#L46), [67](../../../src/hscaffold/model/core/config/README.md#L67), [69](../../../src/hscaffold/model/core/config/README.md#L69), [175-180](../../../src/hscaffold/model/core/config/README.md#L175), [239](../../../src/hscaffold/model/core/config/README.md#L239), [250-253](../../../src/hscaffold/model/core/config/README.md#L250), [256-257](../../../src/hscaffold/model/core/config/README.md#L256), [338](../../../src/hscaffold/model/core/config/README.md#L338), [350-356](../../../src/hscaffold/model/core/config/README.md#L350), [576-580](../../../src/hscaffold/model/core/config/README.md#L576), [584](../../../src/hscaffold/model/core/config/README.md#L584), [734-737](../../../src/hscaffold/model/core/config/README.md#L734) | +34 | −7 |
| [`src/hscaffold/model/core/config/interface/capture/__init__.py`](../../../src/hscaffold/model/core/config/interface/capture/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/core/config/interface/capture/config.py`](../../../src/hscaffold/model/core/config/interface/capture/config.py) | Added | [1-132](../../../src/hscaffold/model/core/config/interface/capture/config.py#L1) | +132 | −0 |
| [`src/hscaffold/model/core/config/interface/capture/exception/__init__.py`](../../../src/hscaffold/model/core/config/interface/capture/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/core/config/interface/capture/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/core/config/interface/capture/exception/capture_config_exceptions.py`](../../../src/hscaffold/model/core/config/interface/capture/exception/capture_config_exceptions.py) | Added | [1-24](../../../src/hscaffold/model/core/config/interface/capture/exception/capture_config_exceptions.py#L1) | +24 | −0 |
| [`src/hscaffold/model/core/config/interface/config.py`](../../../src/hscaffold/model/core/config/interface/config.py) | Modified | [13](../../../src/hscaffold/model/core/config/interface/config.py#L13), [17](../../../src/hscaffold/model/core/config/interface/config.py#L17), [40](../../../src/hscaffold/model/core/config/interface/config.py#L40), [62](../../../src/hscaffold/model/core/config/interface/config.py#L62), [226-252](../../../src/hscaffold/model/core/config/interface/config.py#L226) | +31 | −1 |
| [`src/hscaffold/model/core/config/interface/enums.py`](../../../src/hscaffold/model/core/config/interface/enums.py) | Modified | [7-23](../../../src/hscaffold/model/core/config/interface/enums.py#L7) | +17 | −0 |
| [`src/hscaffold/model/core/config/interface/exception/__init__.py`](../../../src/hscaffold/model/core/config/interface/exception/__init__.py) | Modified | [6](../../../src/hscaffold/model/core/config/interface/exception/__init__.py#L6), [17](../../../src/hscaffold/model/core/config/interface/exception/__init__.py#L17) | +2 | −0 |
| [`src/hscaffold/model/core/config/interface/exception/interface_config_exceptions.py`](../../../src/hscaffold/model/core/config/interface/exception/interface_config_exceptions.py) | Modified | [19-22](../../../src/hscaffold/model/core/config/interface/exception/interface_config_exceptions.py#L19) | +4 | −0 |
| [`src/hscaffold/model/core/config/interface/gui/config.py`](../../../src/hscaffold/model/core/config/interface/gui/config.py) | Modified | [12](../../../src/hscaffold/model/core/config/interface/gui/config.py#L12), [34](../../../src/hscaffold/model/core/config/interface/gui/config.py#L34), [50](../../../src/hscaffold/model/core/config/interface/gui/config.py#L50) | +3 | −0 |
| [`src/hscaffold/model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md) | Modified | [28](../../../src/hscaffold/model/module/spec/README.md#L28), [64-65](../../../src/hscaffold/model/module/spec/README.md#L64), [70](../../../src/hscaffold/model/module/spec/README.md#L70), [94-98](../../../src/hscaffold/model/module/spec/README.md#L94), [170-186](../../../src/hscaffold/model/module/spec/README.md#L170), [725-808](../../../src/hscaffold/model/module/spec/README.md#L725), [833-847](../../../src/hscaffold/model/module/spec/README.md#L833), [988-1004](../../../src/hscaffold/model/module/spec/README.md#L988), [1039](../../../src/hscaffold/model/module/spec/README.md#L1039) | +143 | −3 |
| [`src/hscaffold/model/module/spec/capture/__init__.py`](../../../src/hscaffold/model/module/spec/capture/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/capture/capability/__init__.py`](../../../src/hscaffold/model/module/spec/capture/capability/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/capture/capability/capability.py`](../../../src/hscaffold/model/module/spec/capture/capability/capability.py) | Added | [1-233](../../../src/hscaffold/model/module/spec/capture/capability/capability.py#L1) | +233 | −0 |
| [`src/hscaffold/model/module/spec/capture/capability/exception/__init__.py`](../../../src/hscaffold/model/module/spec/capture/capability/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/module/spec/capture/capability/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/spec/capture/capability/exception/capture_capabilities_exceptions.py`](../../../src/hscaffold/model/module/spec/capture/capability/exception/capture_capabilities_exceptions.py) | Added | [1-31](../../../src/hscaffold/model/module/spec/capture/capability/exception/capture_capabilities_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/spec/capture/enums.py`](../../../src/hscaffold/model/module/spec/capture/enums.py) | Added | [1-30](../../../src/hscaffold/model/module/spec/capture/enums.py#L1) | +30 | −0 |
| [`src/hscaffold/model/module/spec/capture/request/__init__.py`](../../../src/hscaffold/model/module/spec/capture/request/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/capture/request/exception/__init__.py`](../../../src/hscaffold/model/module/spec/capture/request/exception/__init__.py) | Added | [1-37](../../../src/hscaffold/model/module/spec/capture/request/exception/__init__.py#L1) | +37 | −0 |
| [`src/hscaffold/model/module/spec/capture/request/exception/capture_request_exceptions.py`](../../../src/hscaffold/model/module/spec/capture/request/exception/capture_request_exceptions.py) | Added | [1-63](../../../src/hscaffold/model/module/spec/capture/request/exception/capture_request_exceptions.py#L1) | +63 | −0 |
| [`src/hscaffold/model/module/spec/capture/request/request.py`](../../../src/hscaffold/model/module/spec/capture/request/request.py) | Added | [1-346](../../../src/hscaffold/model/module/spec/capture/request/request.py#L1) | +346 | −0 |
| [`src/hscaffold/model/module/spec/capture/result/__init__.py`](../../../src/hscaffold/model/module/spec/capture/result/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/capture/result/exception/__init__.py`](../../../src/hscaffold/model/module/spec/capture/result/exception/__init__.py) | Added | [1-27](../../../src/hscaffold/model/module/spec/capture/result/exception/__init__.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/spec/capture/result/exception/capture_result_exceptions.py`](../../../src/hscaffold/model/module/spec/capture/result/exception/capture_result_exceptions.py) | Added | [1-43](../../../src/hscaffold/model/module/spec/capture/result/exception/capture_result_exceptions.py#L1) | +43 | −0 |
| [`src/hscaffold/model/module/spec/capture/result/result.py`](../../../src/hscaffold/model/module/spec/capture/result/result.py) | Added | [1-239](../../../src/hscaffold/model/module/spec/capture/result/result.py#L1) | +239 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/__init__.py`](../../../src/hscaffold/model/module/spec/screenshot/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/enums.py`](../../../src/hscaffold/model/module/spec/screenshot/enums.py) | Added | [1-34](../../../src/hscaffold/model/module/spec/screenshot/enums.py#L1) | +34 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/exception/__init__.py`](../../../src/hscaffold/model/module/spec/screenshot/exception/__init__.py) | Added | [1-29](../../../src/hscaffold/model/module/spec/screenshot/exception/__init__.py#L1) | +29 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/exception/screenshot_exceptions.py`](../../../src/hscaffold/model/module/spec/screenshot/exception/screenshot_exceptions.py) | Added | [1-47](../../../src/hscaffold/model/module/spec/screenshot/exception/screenshot_exceptions.py#L1) | +47 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/manifest/__init__.py`](../../../src/hscaffold/model/module/spec/screenshot/manifest/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/manifest/entry/__init__.py`](../../../src/hscaffold/model/module/spec/screenshot/manifest/entry/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/manifest/entry/entry.py`](../../../src/hscaffold/model/module/spec/screenshot/manifest/entry/entry.py) | Added | [1-301](../../../src/hscaffold/model/module/spec/screenshot/manifest/entry/entry.py#L1) | +301 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/__init__.py`](../../../src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/__init__.py) | Added | [1-33](../../../src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/__init__.py#L1) | +33 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py`](../../../src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py) | Added | [1-55](../../../src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py#L1) | +55 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/manifest/exception/__init__.py`](../../../src/hscaffold/model/module/spec/screenshot/manifest/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/spec/screenshot/manifest/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/manifest/exception/screenshot_manifest_exceptions.py`](../../../src/hscaffold/model/module/spec/screenshot/manifest/exception/screenshot_manifest_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/module/spec/screenshot/manifest/exception/screenshot_manifest_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/manifest/manifest.py`](../../../src/hscaffold/model/module/spec/screenshot/manifest/manifest.py) | Added | [1-116](../../../src/hscaffold/model/module/spec/screenshot/manifest/manifest.py#L1) | +116 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/result/__init__.py`](../../../src/hscaffold/model/module/spec/screenshot/result/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/result/exception/__init__.py`](../../../src/hscaffold/model/module/spec/screenshot/result/exception/__init__.py) | Added | [1-25](../../../src/hscaffold/model/module/spec/screenshot/result/exception/__init__.py#L1) | +25 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/result/exception/screenshot_result_exceptions.py`](../../../src/hscaffold/model/module/spec/screenshot/result/exception/screenshot_result_exceptions.py) | Added | [1-39](../../../src/hscaffold/model/module/spec/screenshot/result/exception/screenshot_result_exceptions.py#L1) | +39 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/result/result.py`](../../../src/hscaffold/model/module/spec/screenshot/result/result.py) | Added | [1-207](../../../src/hscaffold/model/module/spec/screenshot/result/result.py#L1) | +207 | −0 |
| [`src/hscaffold/model/module/spec/screenshot/screenshot.py`](../../../src/hscaffold/model/module/spec/screenshot/screenshot.py) | Added | [1-263](../../../src/hscaffold/model/module/spec/screenshot/screenshot.py#L1) | +263 | −0 |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Modified | [1197-1311](../../../src/hscaffold/module/spec/README.md#L1197), [1476-1505](../../../src/hscaffold/module/spec/README.md#L1476) | +145 | −0 |
| [`src/hscaffold/module/spec/capture/__init__.py`](../../../src/hscaffold/module/spec/capture/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/capture/browser/__init__.py`](../../../src/hscaffold/module/spec/capture/browser/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/capture/browser/browser.py`](../../../src/hscaffold/module/spec/capture/browser/browser.py) | Added | [1-408](../../../src/hscaffold/module/spec/capture/browser/browser.py#L1) | +408 | −0 |
| [`src/hscaffold/module/spec/capture/browser/factory/__init__.py`](../../../src/hscaffold/module/spec/capture/browser/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/capture/browser/factory/factory.py`](../../../src/hscaffold/module/spec/capture/browser/factory/factory.py) | Added | [1-55](../../../src/hscaffold/module/spec/capture/browser/factory/factory.py#L1) | +55 | −0 |
| [`src/hscaffold/module/spec/capture/capture.py`](../../../src/hscaffold/module/spec/capture/capture.py) | Added | [1-113](../../../src/hscaffold/module/spec/capture/capture.py#L1) | +113 | −0 |
| [`src/hscaffold/module/spec/capture/exception/__init__.py`](../../../src/hscaffold/module/spec/capture/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/module/spec/capture/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/module/spec/capture/exception/capture_errors.py`](../../../src/hscaffold/module/spec/capture/exception/capture_errors.py) | Added | [1-78](../../../src/hscaffold/module/spec/capture/exception/capture_errors.py#L1) | +78 | −0 |
| [`src/hscaffold/module/spec/screenshot/__init__.py`](../../../src/hscaffold/module/spec/screenshot/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/screenshot/exception/__init__.py`](../../../src/hscaffold/module/spec/screenshot/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/module/spec/screenshot/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/module/spec/screenshot/exception/spec_screenshot_errors.py`](../../../src/hscaffold/module/spec/screenshot/exception/spec_screenshot_errors.py) | Added | [1-48](../../../src/hscaffold/module/spec/screenshot/exception/spec_screenshot_errors.py#L1) | +48 | −0 |
| [`src/hscaffold/module/spec/screenshot/file/__init__.py`](../../../src/hscaffold/module/spec/screenshot/file/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/screenshot/file/file.py`](../../../src/hscaffold/module/spec/screenshot/file/file.py) | Added | [1-87](../../../src/hscaffold/module/spec/screenshot/file/file.py#L1) | +87 | −0 |
| [`src/hscaffold/module/spec/screenshot/manifest/__init__.py`](../../../src/hscaffold/module/spec/screenshot/manifest/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/screenshot/manifest/manifest.py`](../../../src/hscaffold/module/spec/screenshot/manifest/manifest.py) | Added | [1-126](../../../src/hscaffold/module/spec/screenshot/manifest/manifest.py#L1) | +126 | −0 |
| [`src/hscaffold/module/spec/screenshot/report/__init__.py`](../../../src/hscaffold/module/spec/screenshot/report/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/screenshot/report/report.py`](../../../src/hscaffold/module/spec/screenshot/report/report.py) | Added | [1-117](../../../src/hscaffold/module/spec/screenshot/report/report.py#L1) | +117 | −0 |
| [`src/hscaffold/module/spec/screenshot/screenshot.py`](../../../src/hscaffold/module/spec/screenshot/screenshot.py) | Added | [1-463](../../../src/hscaffold/module/spec/screenshot/screenshot.py#L1) | +463 | −0 |
| [`src/hscaffold/module/spec/screenshot/source/__init__.py`](../../../src/hscaffold/module/spec/screenshot/source/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/screenshot/source/source.py`](../../../src/hscaffold/module/spec/screenshot/source/source.py) | Added | [1-78](../../../src/hscaffold/module/spec/screenshot/source/source.py#L1) | +78 | −0 |
| [`tests/command/spec/screenshot/test_command.py`](../../../tests/command/spec/screenshot/test_command.py) | Added | [1-138](../../../tests/command/spec/screenshot/test_command.py#L1) | +138 | −0 |
| [`tests/model/core/config/harness/config/test_config.py`](../../../tests/model/core/config/harness/config/test_config.py) | Modified | [23](../../../tests/model/core/config/harness/config/test_config.py#L23), [512](../../../tests/model/core/config/harness/config/test_config.py#L512), [514](../../../tests/model/core/config/harness/config/test_config.py#L514), [519-528](../../../tests/model/core/config/harness/config/test_config.py#L519) | +13 | −3 |
| [`tests/model/core/config/interface/capture/test_config.py`](../../../tests/model/core/config/interface/capture/test_config.py) | Added | [1-114](../../../tests/model/core/config/interface/capture/test_config.py#L1) | +114 | −0 |
| [`tests/model/core/config/interface/gui/test_config.py`](../../../tests/model/core/config/interface/gui/test_config.py) | Modified | [13](../../../tests/model/core/config/interface/gui/test_config.py#L13), [37-39](../../../tests/model/core/config/interface/gui/test_config.py#L37), [56](../../../tests/model/core/config/interface/gui/test_config.py#L56), [70](../../../tests/model/core/config/interface/gui/test_config.py#L70), [72](../../../tests/model/core/config/interface/gui/test_config.py#L72), [103](../../../tests/model/core/config/interface/gui/test_config.py#L103), [117](../../../tests/model/core/config/interface/gui/test_config.py#L117), [150-161](../../../tests/model/core/config/interface/gui/test_config.py#L150) | +21 | −3 |
| [`tests/model/core/config/interface/test_config.py`](../../../tests/model/core/config/interface/test_config.py) | Modified | [16](../../../tests/model/core/config/interface/test_config.py#L16), [20](../../../tests/model/core/config/interface/test_config.py#L20), [45](../../../tests/model/core/config/interface/test_config.py#L45), [61](../../../tests/model/core/config/interface/test_config.py#L61), [77](../../../tests/model/core/config/interface/test_config.py#L77), [165](../../../tests/model/core/config/interface/test_config.py#L165), [185](../../../tests/model/core/config/interface/test_config.py#L185), [194-210](../../../tests/model/core/config/interface/test_config.py#L194), [238](../../../tests/model/core/config/interface/test_config.py#L238) | +25 | −3 |
| [`tests/model/core/config/interface/test_enums.py`](../../../tests/model/core/config/interface/test_enums.py) | Modified | [7](../../../tests/model/core/config/interface/test_enums.py#L7), [24-38](../../../tests/model/core/config/interface/test_enums.py#L24) | +16 | −1 |
| [`tests/model/module/spec/capture/capability/test_capability.py`](../../../tests/model/module/spec/capture/capability/test_capability.py) | Added | [1-141](../../../tests/model/module/spec/capture/capability/test_capability.py#L1) | +141 | −0 |
| [`tests/model/module/spec/capture/request/test_request.py`](../../../tests/model/module/spec/capture/request/test_request.py) | Added | [1-181](../../../tests/model/module/spec/capture/request/test_request.py#L1) | +181 | −0 |
| [`tests/model/module/spec/capture/result/test_result.py`](../../../tests/model/module/spec/capture/result/test_result.py) | Added | [1-150](../../../tests/model/module/spec/capture/result/test_result.py#L1) | +150 | −0 |
| [`tests/model/module/spec/capture/test_enums.py`](../../../tests/model/module/spec/capture/test_enums.py) | Added | [1-48](../../../tests/model/module/spec/capture/test_enums.py#L1) | +48 | −0 |
| [`tests/model/module/spec/screenshot/manifest/entry/test_entry.py`](../../../tests/model/module/spec/screenshot/manifest/entry/test_entry.py) | Added | [1-194](../../../tests/model/module/spec/screenshot/manifest/entry/test_entry.py#L1) | +194 | −0 |
| [`tests/model/module/spec/screenshot/manifest/test_manifest.py`](../../../tests/model/module/spec/screenshot/manifest/test_manifest.py) | Added | [1-139](../../../tests/model/module/spec/screenshot/manifest/test_manifest.py#L1) | +139 | −0 |
| [`tests/model/module/spec/screenshot/result/test_result.py`](../../../tests/model/module/spec/screenshot/result/test_result.py) | Added | [1-140](../../../tests/model/module/spec/screenshot/result/test_result.py#L1) | +140 | −0 |
| [`tests/model/module/spec/screenshot/test_enums.py`](../../../tests/model/module/spec/screenshot/test_enums.py) | Added | [1-41](../../../tests/model/module/spec/screenshot/test_enums.py#L1) | +41 | −0 |
| [`tests/model/module/spec/screenshot/test_screenshot.py`](../../../tests/model/module/spec/screenshot/test_screenshot.py) | Added | [1-159](../../../tests/model/module/spec/screenshot/test_screenshot.py#L1) | +159 | −0 |
| [`tests/module/spec/capture/browser/conftest.py`](../../../tests/module/spec/capture/browser/conftest.py) | Added | [1-68](../../../tests/module/spec/capture/browser/conftest.py#L1) | +68 | −0 |
| [`tests/module/spec/capture/browser/factory/test_factory.py`](../../../tests/module/spec/capture/browser/factory/test_factory.py) | Added | [1-22](../../../tests/module/spec/capture/browser/factory/test_factory.py#L1) | +22 | −0 |
| [`tests/module/spec/capture/browser/test_browser.py`](../../../tests/module/spec/capture/browser/test_browser.py) | Added | [1-230](../../../tests/module/spec/capture/browser/test_browser.py#L1) | +230 | −0 |
| [`tests/module/spec/capture/exception/test_capture_errors.py`](../../../tests/module/spec/capture/exception/test_capture_errors.py) | Added | [1-62](../../../tests/module/spec/capture/exception/test_capture_errors.py#L1) | +62 | −0 |
| [`tests/module/spec/capture/stand_in_capture.py`](../../../tests/module/spec/capture/stand_in_capture.py) | Added | [1-65](../../../tests/module/spec/capture/stand_in_capture.py#L1) | +65 | −0 |
| [`tests/module/spec/capture/test_capture.py`](../../../tests/module/spec/capture/test_capture.py) | Added | [1-109](../../../tests/module/spec/capture/test_capture.py#L1) | +109 | −0 |
| [`tests/module/spec/screenshot/conftest.py`](../../../tests/module/spec/screenshot/conftest.py) | Added | [1-16](../../../tests/module/spec/screenshot/conftest.py#L1) | +16 | −0 |
| [`tests/module/spec/screenshot/exception/test_spec_screenshot_errors.py`](../../../tests/module/spec/screenshot/exception/test_spec_screenshot_errors.py) | Added | [1-61](../../../tests/module/spec/screenshot/exception/test_spec_screenshot_errors.py#L1) | +61 | −0 |
| [`tests/module/spec/screenshot/file/test_file.py`](../../../tests/module/spec/screenshot/file/test_file.py) | Added | [1-65](../../../tests/module/spec/screenshot/file/test_file.py#L1) | +65 | −0 |
| [`tests/module/spec/screenshot/helpers.py`](../../../tests/module/spec/screenshot/helpers.py) | Added | [1-188](../../../tests/module/spec/screenshot/helpers.py#L1) | +188 | −0 |
| [`tests/module/spec/screenshot/manifest/test_manifest.py`](../../../tests/module/spec/screenshot/manifest/test_manifest.py) | Added | [1-133](../../../tests/module/spec/screenshot/manifest/test_manifest.py#L1) | +133 | −0 |
| [`tests/module/spec/screenshot/report/test_report.py`](../../../tests/module/spec/screenshot/report/test_report.py) | Added | [1-105](../../../tests/module/spec/screenshot/report/test_report.py#L1) | +105 | −0 |
| [`tests/module/spec/screenshot/source/test_source.py`](../../../tests/module/spec/screenshot/source/test_source.py) | Added | [1-92](../../../tests/module/spec/screenshot/source/test_source.py#L1) | +92 | −0 |
| [`tests/module/spec/screenshot/test_screenshot.py`](../../../tests/module/spec/screenshot/test_screenshot.py) | Added | [1-197](../../../tests/module/spec/screenshot/test_screenshot.py#L1) | +197 | −0 |
| **96 files** | | | **+7487** | **−26** |
<!-- /changes -->

- [`src/hscaffold/command/spec/gui/screenshots.py`](../../../src/hscaffold/command/spec/gui/screenshots.py) and [`src/hscaffold/command/spec/mockups.py`](../../../src/hscaffold/command/spec/mockups.py), lines [`76-79`](../../../src/hscaffold/command/spec/mockups.py#L76-L79): the new command class, which holds no logic, and its registration in the `gui` group. It sits in a `gui/` sub-folder, not in `command/spec/screenshots.py` as the plan said, to keep the folder within five files.
- [`src/hscaffold/model/core/config/interface/capture/`](../../../src/hscaffold/model/core/config/interface/capture/config.py), [`interface/config.py`](../../../src/hscaffold/model/core/config/interface/config.py), [`interface/enums.py`](../../../src/hscaffold/model/core/config/interface/enums.py), [`interface/gui/config.py`](../../../src/hscaffold/model/core/config/interface/gui/config.py): the `gui.capture` section with its four exceptions, and the `engine` key of an interface.
- [`src/hscaffold/model/module/spec/capture/`](../../../src/hscaffold/model/module/spec/capture/enums.py): the capture models `CaptureCapabilities`, `CaptureRequest` and `CaptureResult`, each with its own exceptions, in kebab-case aliases.
- [`src/hscaffold/model/module/spec/screenshot/`](../../../src/hscaffold/model/module/spec/screenshot/screenshot.py): the `Screenshot`, `ScreenshotManifest`, `ScreenshotEntry` and `ScreenshotResult` models. The manifest checks paths are distinct and sorts them ([`manifest.py:65`](../../../src/hscaffold/model/module/spec/screenshot/manifest/manifest.py#L65)).
- [`src/hscaffold/module/spec/capture/`](../../../src/hscaffold/module/spec/capture/capture.py): the abstract `Capture`, `BrowserCapture` on Playwright and its factory.
- [`src/hscaffold/module/spec/screenshot/`](../../../src/hscaffold/module/spec/screenshot/screenshot.py): the flow, the source digest, the file publisher, the manifest file and the report.
- The READMEs of [`command`](../../../src/hscaffold/command/README.md), [`model/core/config`](../../../src/hscaffold/model/core/config/README.md), [`model/module/spec`](../../../src/hscaffold/model/module/spec/README.md) and [`module/spec`](../../../src/hscaffold/module/spec/README.md): the new classes, diagrams and the flow, as TKT-29 asks.
- [`tests/`](../../../tests/module/spec/screenshot/test_screenshot.py): tests that mirror each source file, including the flow with a stand-in capture ([`tests/module/spec/capture/stand_in_capture.py`](../../../tests/module/spec/capture/stand_in_capture.py)), the browser, and the command ([`tests/command/spec/screenshot/test_command.py`](../../../tests/command/spec/screenshot/test_command.py)). [`tests/model/core/config/harness/config/test_config.py`](../../../tests/model/core/config/harness/config/test_config.py) now accepts `gui.capture` and still refuses `gui.adopt`.

## 🧪 How to test it

```bash
uv run pytest tests/model/module/spec tests/module/spec tests/command/spec -n 2
uv run pytest tests/convention -n 2
uv run mypy src tests
```

The first runs the models, the flow, the browser capture and the command. The second checks the conventions on the new files. The third checks the types.

## 🧾 Evidence

- [Pytest](tests-evidences/pytest.txt): 30544 passed, 39 skipped.
- [Mypy](tests-evidences/mypy.txt): no issues.
- [Ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [Merged onto origin/develop](tests-evidences/onto-develop.txt), [verdict](tests-evidences/verdict.json): passed.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`docs/tickets/T3.11/TICKET.md`](TICKET.md), [`src/hscaffold/command/spec/gui/screenshots.py`](../../../src/hscaffold/command/spec/gui/screenshots.py), [`src/hscaffold/command/spec/mockups.py`](../../../src/hscaffold/command/spec/mockups.py) | The ticket and the plan put the command at `command/spec/screenshots.py`. It is in `command/spec/gui/screenshots.py`, to stay within five files per folder. Move `SpecMockupsCommand` into `command/spec/gui/` too, so the group lives in one folder. |
| [`src/hscaffold/module/spec/screenshot/screenshot.py`](../../../src/hscaffold/module/spec/screenshot/screenshot.py) | `screenshots()` launches Chromium twice, once to probe and once in `_capture_all`, and requires a browser even when every interface is native, which exits 2 where only "not captured" rows would be printed. Probe only when a target needs capturing, or let the capture's own `initialize` raise `SECaptureUnavailableError`. |
| [`src/hscaffold/module/spec/screenshot/screenshot.py`](../../../src/hscaffold/module/spec/screenshot/screenshot.py), [`src/hscaffold/module/spec/capture/capture.py`](../../../src/hscaffold/module/spec/capture/capture.py) | When `SECaptureUnavailableError` ends `Capture.run` partway, the staging PNGs of captures that already succeeded are never settled and stay as hidden `.<name>.staging.png` files. Discard every pending staging file when `_capture_all` raises. |
| [`src/hscaffold/module/spec/screenshot/source/source.py`](../../../src/hscaffold/module/spec/screenshot/source/source.py) | The digest leaves out the engine and browser version. E-F10-04 lists "engine version" among the sources, and REQ-T12-06 asks that another machine not make every screenshot stale. Raise the contradiction between the two pages with the owner as a question. |
| [`src/hscaffold/model/core/config/interface/capture/config.py`](../../../src/hscaffold/model/core/config/interface/capture/config.py) | `validate_clock`, `validate_locale` and `validate_timezone` use `re.match` with a `$` pattern, which accepts a trailing newline. Use `re.fullmatch`, as `CaptureResult.validate_digest` does. |
| [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) | The bullet still reads "Two keys are refused until...", but only `gui.adopt` is refused now. Make the heading singular. |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | The Status callout (line 34) still says the screenshots "come with T3.11 and T3.12". Say T3.11 takes them and T3.12 brings the checks. |

The relayed request about the two macOS jobs was addressed to the coordinator, so this ticket changes nothing for it (TKT-19).
