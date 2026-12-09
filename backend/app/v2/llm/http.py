# ruff: noqa: E501
"""Minimal HTTP for the LLM providers (standard library only, no new dependency).

Errors are reduced to an `LLMError` kind and raised `from None`, so the original exception (which can carry a
URL or response body) is never chained, printed or logged. Keys travel only in headers, never in URLs.
Tests replace `urlopen` here; they never reach the network.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from collections.abc import Iterator

from backend.app.v2.llm.base import LLMError

urlopen = urllib.request.urlopen  # replaced in tests
# Groq sits behind Cloudflare, which rejects the default "Python-urllib" agent with 403 (seen as "auth").
USER_AGENT = "LexGuard-AI/2.0"


def _kind_for_status(code: int) -> str:
    if code in (401, 403):
        return "auth"
    if code == 429:
        return "rate_limited"
    if code >= 500:
        return "server_error"
    return "bad_request"


def _open(url: str, payload: dict, headers: dict[str, str], timeout: float):  # noqa: ANN202
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json", "User-Agent": USER_AGENT, **headers})
    try:
        return urlopen(req, timeout=timeout)  # noqa: S310 (fixed provider URLs only)
    except urllib.error.HTTPError as e:
        code = e.code
        try:
            e.close()
        except Exception:  # noqa: BLE001
            pass
        raise LLMError(_kind_for_status(code)) from None
    except TimeoutError:
        raise LLMError("timeout") from None
    except urllib.error.URLError as e:
        raise LLMError("timeout" if isinstance(e.reason, TimeoutError) else "unreachable") from None
    except OSError:
        raise LLMError("unreachable") from None


def post_json(url: str, payload: dict, headers: dict[str, str], timeout: float) -> dict:
    r = _open(url, payload, headers, timeout)
    try:
        return json.loads(r.read().decode("utf-8"))
    except TimeoutError:
        raise LLMError("timeout") from None
    except (ValueError, OSError):
        raise LLMError("bad_response") from None
    finally:
        r.close()


def post_lines(url: str, payload: dict, headers: dict[str, str], timeout: float) -> Iterator[str]:
    """Yield response lines (NDJSON or SSE) as they arrive."""
    r = _open(url, payload, headers, timeout)
    try:
        for raw in r:
            yield raw.decode("utf-8", "replace").rstrip("\r\n")
    except TimeoutError:
        raise LLMError("timeout") from None
    except OSError:
        raise LLMError("unreachable") from None
    finally:
        r.close()


def loads(line: str) -> dict:
    try:
        d = json.loads(line)
    except ValueError:
        raise LLMError("bad_response") from None
    if not isinstance(d, dict):
        raise LLMError("bad_response")
    return d
