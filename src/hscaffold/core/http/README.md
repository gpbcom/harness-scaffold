<p align="center">
  <h1 align="center">🌐 <code>http/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="httpx" src="https://img.shields.io/badge/http-httpx-0A7E8C">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The one HTTP path of the engine</b>: an <b>HttpExchange</b> sends one <b>HttpRequest</b> once, reads the whole answer and
  keeps its status, headers and body. Its <b>HttpExchangeFactory</b> validates the request before any exchange is built, and
  the library's own logs are <b>silenced</b> while the request is sent, so that <b>a credential in an address, a header or a
  body never reaches a log</b>.
</p>

> [!NOTE]
> **Status:** T9.24 writes the exchange, its factory, the filter of the library's logs and the errors of the folder. Four
> callers use it: the adapters' [`HttpClient`](../../extension/adapter/http/client.py), [`ScreenLinks`](../../module/adoption/screen/link/link.py),
> [`RunningApplication`](../../module/adoption/screen/application/application.py) and
> [`PackageIndex`](../../../../packaging/pypi/index.py), each of which builds an exchange through `HttpExchangeFactory`.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The folder is the one place where the engine sends an HTTP request. A caller gives a method, an address, headers and a body
to [`HttpExchangeFactory`](exchange/factory/factory.py), which validates them as an
[`HttpRequest`](../../model/core/http/request/request.py) and builds an [`HttpExchange`](exchange/exchange.py). The exchange is
a runnable: it opens an `httpx.AsyncClient` in `initialize`, sends the request once in `run`, and closes the client in `close`.
Its `execute()` calls the three, and closes whatever happens.

The folder sits in the `hscaffold` package of the [repository layout](../../../../docs/specs/03-technical/repository-layout.md),
in the `core` layer. It imports the models of [`model/core/http/`](../../model/core/http/README.md), the runnable base of
[`core/runnable/`](../runnable/README.md) and the root exception of [`core/exception/`](../exception/README.md), and nothing
above it.

Four callers build an exchange through `HttpExchangeFactory` for the requests they send: the adapters'
[`HttpClient`](../../extension/adapter/http/client.py) (`_exchange`), [`ScreenLinks`](../../module/adoption/screen/link/link.py)
(`_answer`), [`RunningApplication`](../../module/adoption/screen/application/application.py) (`_probe`) and
[`PackageIndex`](../../../../packaging/pypi/index.py). It delivers the following specifications:

| Delivers | Specification |
| --- | --- |
| Every class that does network input and output is a runnable, in `src/` and `packaging/` | [REQ-T01-10](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) |
| One path for every one-off call, the HTTP ones included | [D59](../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) |
| No credential in a configuration file or a log | [REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) |

## 💼 Business logic

- **Every answer is an answer.** A status such as `404` or `500` is read and returned to the caller, who decides what it means.
  Only a request that gets no answer at all is a failure of the exchange.
- **A redirect is not followed.** The exchange never sends the request to another address on its own, so that the caller sees
  the address it asked for and no credential reaches a second host.
- **A credential in the address is dropped.** A user name and password written in the address are removed before the request is
  sent, so that they are not sent to the host as part of the address.
- **The environment decides the proxy only on request.** The proxy and certificate variables of the environment apply only when
  `trust_env` is true, which is false by default.
- **Nothing sensitive is logged or quoted.** The exchange logs the method and the status, and the type of an error. It never logs
  or quotes the address, a header or the body, and the library's own logs are silenced while the request is sent
  ([REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## ⚙️ How it works

```mermaid
sequenceDiagram
    participant Caller
    participant Factory as HttpExchangeFactory
    participant Exchange as HttpExchange
    participant Filter as HttpExchangeFilter
    participant Client as httpx.AsyncClient
    Caller->>Factory: method, address, headers, body
    Factory->>Factory: validate as HttpRequest
    Factory->>Exchange: create()
    Caller->>Exchange: execute()
    Exchange->>Client: initialize, open with follow_redirects off
    Exchange->>Filter: enter, silence the library's logs
    Exchange->>Client: request once, without the user in the address
    Client-->>Exchange: status, headers, body
    Exchange->>Filter: exit, restore the logs
    Exchange->>Client: close
    Exchange-->>Caller: status, headers, body
```

1. **The request is validated.** [`HttpExchangeFactory`](exchange/factory/factory.py) builds an
   [`HttpRequest`](../../model/core/http/request/request.py) from its arguments at construction, so a refused value fails before
   any exchange exists. Its `create()` returns a new, uninitialised [`HttpExchange`](exchange/exchange.py) of that request.
2. **The client is opened.** [`initialize()`](exchange/exchange.py) opens an `httpx.AsyncClient` with the request's timeout,
   `follow_redirects=False` and the request's `trust_env`.
3. **The request is sent once.** [`run()`](exchange/exchange.py) sends the method in upper case, with the address stripped of
   its user information, the headers and the body. The send runs inside [`HttpExchangeFilter`](exchange/filter/filter.py), a
   context manager that drops the records of `httpx` and `httpcore` made by the current task only, so that another user of
   `httpx` keeps its own logs.
4. **The answer is kept.** The status, the headers, lower-cased by name, and the whole body are stored on the exchange. The
   exchange logs the method and the status at `INFO`.
5. **A failure is mapped.** When no answer comes, the library's error becomes an
   [`SEHttpUnreachable`](exception/http_errors.py), whose message names only the type of the error, and the exchange logs that
   type at `ERROR` before it raises.
6. **The client is closed.** [`close()`](exchange/exchange.py) closes the client if one is open, so it is safe after a failed or
   partial `initialize`.

### The entity folders of the package

| Folder | Holds |
| --- | --- |
| [`exchange/`](exchange/exchange.py) | `HttpExchange`, the runnable that sends the request |
| [`exchange/factory/`](exchange/factory/factory.py) | `HttpExchangeFactory`, which validates a request and builds its exchanges |
| [`exchange/filter/`](exchange/filter/filter.py) | `HttpExchangeFilter`, which silences the library's logs while a request is sent |
| [`exception/`](exception/http_errors.py) | The `SEHttpError` family |

### The attributes read after execute()

The exchange has no return value. After `execute()`, a caller reads its attributes: The requests and the answers themselves are unchanged: only `headers` of the exchange is a list of
entries, so that no field of a model is a dictionary.

| Attribute | Holds |
| --- | --- |
| `status` | The status of the answer, `0` when no answer came |
| `headers` | The headers of the answer, a list with one entry per header (its lower-case name and its value), in the order of the answer, empty when no answer came (a list of entries, never a dictionary, D66) |
| `body` | The body of the answer, empty when no answer came |

### The errors

| Error | Raised when |
| --- | --- |
| `SEHttpError` | The base class of every error of an exchange. It is raised when the exchange is run before it is initialised |
| `SEHttpUnreachable` | The request gets no answer: no connection, no name resolution, a timeout, a cut answer, an unsupported scheme or an invalid address |

A refused value of the request is not in this family: it raises the errors of
[`model/core/http/`](../../model/core/http/README.md) when the factory is built.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
src/hscaffold/core/http/
├── __init__.py                  # The package of the HTTP exchange
├── exception/                   # The SEHttpError family
│   ├── __init__.py              # Re-exports SEHttpError and SEHttpUnreachable
│   └── http_errors.py           # SEHttpError and SEHttpUnreachable
└── exchange/                    # The HTTP exchange, one request sent once
    ├── __init__.py
    ├── exchange.py              # HttpExchange, the AsyncRunnable that sends the request
    ├── factory/                 # The factory of the exchanges
    │   ├── __init__.py
    │   └── factory.py           # HttpExchangeFactory, which validates and builds exchanges
    └── filter/                  # The filter of the library's logs
        ├── __init__.py
        └── filter.py            # HttpExchangeFilter, which drops the records of httpx while a request is sent
```

## 🚀 Usage

A caller builds the factory of its request, then runs one exchange of it:

```python
from hscaffold.core.http.exchange.factory.factory import HttpExchangeFactory


async def fetch_status(address: str) -> int:
    exchange = HttpExchangeFactory("get", address, timeout_s=10.0).create()
    await exchange.execute()
    return exchange.status
```

`execute()` closes the client whatever happens, so the status and the body are read straight after it.

## ✅ Testing

```bash
uv run pytest tests/core/http -n 2
```

The tests are in [`tests/core/http/`](../../../../tests/core/http/): one folder for the exchange, with its answer, its failure,
its concurrency and its secrets, one for the factory, and one file for the errors.

## 📖 Related documentation

- [`model/core/http/`, the request and its method](../../model/core/http/README.md).
- [`core/runnable/`, the runnable base that the exchange extends](../runnable/README.md).
- [`core/call/`, the guards that retry the calls of the engine](../call/README.md).
- [REQ-T01-10, every class that does network input and output is a runnable](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md).
- [D59, one path for every one-off agent call](../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).
- [REQ-T08-03, no credential in a configuration file or a log](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
