<p align="center">
  <h1 align="center">📐 <code>model/core/http/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The HTTP request of the engine</b>: an <b>HttpRequest</b> holds the method, the address, the headers, the body, the timeout
  and whether the environment applies, and an <b>HttpMethod</b> lists the six methods it may use. Every field is <b>checked on
  construction</b>, so that a wrong request is refused before any exchange is built.
</p>

> [!NOTE]
> **Status:** T9.24 writes `HttpRequest`, `HttpMethod` and the exceptions of the request. The model only validates and never logs:
> the exchange of [`core/http/`](../../../core/http/README.md) sends it, and its factory builds it from the arguments of a
> caller.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🔧 Configuration](#-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the models of an HTTP request, in the `model` layer of the `hscaffold` package. The layer imports only
`hscaffold.model` and `hscaffold.core.exception`, and never logs. The models are Pydantic models, as the decision of the engine
requires ([D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)).

The request is read by [`core/http/`](../../../core/http/README.md), which sends it. The folder sits in the `hscaffold` package of
the [repository layout](../../../../../docs/specs/03-technical/repository-layout.md), beside the models of the other `core`
folders, such as [`model/core/call/`](../call/README.md). It delivers the following specifications:

| Delivers | Specification |
| --- | --- |
| The request the engine sends: its method, its address, its headers, its body and its timeout | [REQ-T01-10](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) |
| No credential in a configuration file or a log | [REQ-T08-03](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) |

## 💼 Business logic

- **A request is checked before it is sent.** A method that is not one of the six, an empty address, headers that are not a
  mapping of distinct names to text, a body that is not bytes, a timeout outside its bounds or a flag that is not a boolean is
  refused, with its field named, so that the fault is found before the network is touched.
- **A request is fixed once built.** The request is frozen and unknown keys are refused, so that the request sent is the one
  that was checked.
- **The address is only stripped here.** Its scheme is not checked by the model: an unsupported scheme is refused when the
  exchange sends it, as a request that gets no answer ([`core/http/`](../../../core/http/README.md)).
- **A default applies when a field is left out.** A request with no timeout waits 30 seconds, and the environment's proxy and
  certificate variables apply only when `trust_env` is set, which it is not by default.

## ⚙️ How it works

```mermaid
flowchart LR
    arguments[method, address, headers, body, timeout_s, trust_env] -->|model_validate| request[HttpRequest]
    request -->|validators| method[validate_method: HttpMethod]
    request -->|validators| address[validate_address: stripped]
    request -->|validators| headers[validate_headers: stripped names]
    request -->|validators| body[validate_body: bytes or None]
    request -->|validators| timeout[validate_timeout_s: 0 < value <= 3600]
    request -->|validators| env[validate_trust_env: boolean]
```

1. **The method is read.** [`HttpRequest`](request/request.py) accepts a member of [`HttpMethod`](enums.py) or its name in any
   case, and stores the member.
2. **The address is stripped.** The address must be a non-empty string once its spaces are removed.
3. **The headers are checked.** A missing value becomes no header. The names are stripped, and each one must be a non-empty
   string with a string value. Two names that are equal once stripped refuse the whole mapping.
4. **The body is kept as bytes.** A body is bytes or nothing. Text is refused.
5. **The timeout is bounded.** A number above `TIMEOUT_S_MIN` and at most `TIMEOUT_S_MAX` is kept as a float. A missing value
   becomes 30 seconds. A boolean is refused, because Python reads it as an integer.
6. **The environment flag is checked.** A missing value becomes `False`, and anything but a boolean is refused.

The model holds the rules and never calls a function, logs or reads a file.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
src/hscaffold/model/core/http/
├── __init__.py                       # The package of the HTTP request models
├── enums.py                          # HttpMethod, the six methods of a request
└── request/                          # The HTTP request
    ├── __init__.py
    ├── request.py                    # HttpRequest, with its fields and validators
    └── exception/                    # The SEInvalidHttpRequestException family
        ├── __init__.py               # Re-exports the exceptions of the request
        └── http_request_exceptions.py # The base class and one error per field
```

## 🔧 Configuration

The fields of an [`HttpRequest`](request/request.py) are set by the caller, not read from a file. Each one has these defaults and
bounds:

| Field | Type | Default | Bounds | Meaning |
| --- | --- | --- | --- | --- |
| `method` | [`HttpMethod`](enums.py) | none, required | one of `delete`, `get`, `head`, `patch`, `post`, `put`, in any case | The method of the request |
| `address` | `str` | none, required | a non-empty string, stripped | Where the request is sent |
| `headers` | `Dict[str, str]` | `{}` | distinct non-empty names, text values | The headers, by name |
| `body` | `Optional[bytes]` | `None` | bytes, or nothing | The bytes sent, if any |
| `timeout_s` | `float` | `30.0` | above `TIMEOUT_S_MIN` (0.0), at most `TIMEOUT_S_MAX` (3600.0) | How long the request may take, in seconds |
| `trust_env` | `bool` | `False` | true or false | Whether the proxy and certificate variables of the environment apply |

The model is frozen and refuses unknown keys.

### The methods

| Member | Value | Meaning |
| --- | --- | --- |
| `DELETE` | `delete` | Removes a resource |
| `GET` | `get` | Reads a resource |
| `HEAD` | `head` | Reads the headers of a resource only |
| `PATCH` | `patch` | Changes a part of a resource |
| `POST` | `post` | Sends data to a resource |
| `PUT` | `put` | Writes a resource |

### The errors

| Error | Raised when |
| --- | --- |
| `SEInvalidHttpRequestException` | The base class of every error of a request |
| `SEHttpRequestInvalidMethod` | `method` is not one of the methods |
| `SEHttpRequestInvalidAddress` | `address` is not a non-empty string |
| `SEHttpRequestInvalidHeaders` | `headers` is not a mapping of distinct non-empty names to strings |
| `SEHttpRequestInvalidBody` | `body` is neither bytes nor nothing |
| `SEHttpRequestInvalidTimeoutS` | `timeout_s` is not a number within its bounds |
| `SEHttpRequestInvalidTrustEnv` | `trust_env` is not a boolean |

The errors are in [`request/exception/`](request/exception/http_request_exceptions.py), and each is a
`SEInvalidModelException` of [`core/exception/`](../../../core/exception/README.md).

## ✅ Testing

```bash
uv run pytest tests/model/core/http -n 2
```

The tests are in [`tests/model/core/http/`](../../../../../tests/model/core/http/): one file for the request, which tests each
field's defaults and bounds, and one for the methods.

## 📖 Related documentation

- [`core/http/`, the exchange that sends the request](../../../core/http/README.md).
- [`model/core/call/`, the retry policies of the call guards](../call/README.md).
- [REQ-T01-10, every class that does network input and output is a runnable](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md).
- [REQ-T08-03, no credential in a configuration file or a log](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).
- [D59, one path for every one-off agent call](../../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
