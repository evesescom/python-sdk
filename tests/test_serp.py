"""Tests for the serp module. Uses a fake session (no network)."""

from __future__ import annotations

import unittest
import json
from typing import Any, Dict, List, Tuple

from eveses import Eveses


class _FakeResponse:
    def __init__(self, status_code: int, body: Any) -> None:
        self.status_code = status_code
        self._body = body
        self.headers = {"Content-Type": "application/json"}
        self.reason = "OK"
        self.text = json.dumps(body)

    @property
    def ok(self) -> bool:
        return 200 <= self.status_code < 300

    def json(self) -> Any:
        return self._body


class _FakeSession:
    def __init__(self, responses: List[_FakeResponse]) -> None:
        self._queue = list(responses)
        self.calls: List[Tuple[str, str, Dict[str, Any]]] = []

    def request(self, method: str, url: str, **kwargs: Any) -> _FakeResponse:
        self.calls.append((method, url, kwargs))
        return self._queue.pop(0)


class SerpTests(unittest.TestCase):
    def test_usage_sends_filters_and_returns_body(self) -> None:
        body = {
            "data": [{"id": "r1", "type": "search", "units": 1, "cached": False, "cost_micro_usd": 1500}],
            "summary": {"today": {"requests": 1, "cost_micro_usd": 1500}, "last_30_days": {"requests": 1, "cost_micro_usd": 1500}},
            "meta": {"next_cursor": None, "has_more": False, "unbilled_micro_usd": 1500},
        }
        session = _FakeSession([_FakeResponse(200, body)])
        client = Eveses(api_key="k", base_url="https://x.test", session=session)

        res = client.serp.usage(type="search", cursor="9", limit=5)

        method, url, kwargs = session.calls[0]
        self.assertEqual(method, "GET")
        self.assertEqual(url, "https://x.test/api/v1/serp/usage")
        self.assertEqual(kwargs["params"], {"type": "search", "cursor": "9", "limit": 5})
        self.assertEqual(res["summary"]["today"]["requests"], 1)
        self.assertEqual(res["data"][0]["id"], "r1")


if __name__ == "__main__":
    unittest.main()
