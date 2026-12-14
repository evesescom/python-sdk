"""
Tests for the browser and serp modules. Uses a fake session (no network);
asserts method / url / body on the wire.
"""

from __future__ import annotations

import json
import unittest
from typing import Any, Dict, List, Optional, Tuple

from eveses import Eveses


class _FakeResponse:
    def __init__(self, status_code: int, body: Any = None, headers: Optional[Dict[str, str]] = None,
                 content: bytes = b"") -> None:
        self.status_code = status_code
        self._body = body
        self.headers = {"Content-Type": "application/json", **(headers or {})}
        self.reason = "OK" if 200 <= status_code < 300 else "Error"
        self.text = "" if body is None else json.dumps(body)
        self.content = content

    @property
    def ok(self) -> bool:
        return 200 <= self.status_code < 300

    def json(self) -> Any:
        if self._body is None:
            raise ValueError("no body")
        return self._body


class _FakeSession:
    def __init__(self, responses: List[_FakeResponse]) -> None:
        self._queue = list(responses)
        self.calls: List[Tuple[str, str, Dict[str, Any]]] = []

    def request(self, method: str, url: str, **kwargs: Any) -> _FakeResponse:
        self.calls.append((method, url, kwargs))
        if not self._queue:
            raise AssertionError("FakeSession: no more responses queued")
        return self._queue.pop(0)


class BrowserTests(unittest.TestCase):
    def _client(self, responses: List[_FakeResponse]) -> Tuple[Eveses, _FakeSession]:
        session = _FakeSession(responses)
        client = Eveses(api_key="k", base_url="https://x.test", session=session)
        return client, session

    def test_start_sends_only_set_params(self) -> None:
        client, session = self._client([
            _FakeResponse(201, {"id": "s1", "websocket_url": "wss://w", "live_view_url": "https://l"}),
        ])
        res = client.browser.start(use_proxy=True, proxy_country="de", record=True, block_ads=False)
        self.assertEqual(res["websocket_url"], "wss://w")
        method, url, kwargs = session.calls[0]
        self.assertEqual((method, url), ("POST", "https://x.test/api/v1/browser/sessions"))
        self.assertEqual(json.loads(kwargs["data"]), {
            "use_proxy": True, "proxy_country": "de", "record": True, "block_ads": False,
        })

    def test_list_unwraps_sessions(self) -> None:
        client, session = self._client([_FakeResponse(200, {"sessions": [{"id": "a"}, {"id": "b"}]})])
        self.assertEqual(client.browser.list(), [{"id": "a"}, {"id": "b"}])
        self.assertEqual(session.calls[0][1], "https://x.test/api/v1/browser/sessions")

    def test_rates(self) -> None:
        client, session = self._client([_FakeResponse(200, {"max_minutes": 240})])
        self.assertEqual(client.browser.rates()["max_minutes"], 240)
        self.assertEqual(session.calls[0][1], "https://x.test/api/v1/browser/rates")

    def test_release_path_is_encoded(self) -> None:
        client, session = self._client([_FakeResponse(200, {"id": "a/b", "status": "released"})])
        client.browser.release("a/b")
        method, url, _ = session.calls[0]
        self.assertEqual((method, url), ("POST", "https://x.test/api/v1/browser/sessions/a%2Fb/release"))

    def test_set_proxy_body(self) -> None:
        client, session = self._client([_FakeResponse(200, {"country": "fr"})])
        client.browser.set_proxy("s1", country="fr", rotate=True)
        method, url, kwargs = session.calls[0]
        self.assertEqual((method, url), ("POST", "https://x.test/api/v1/browser/sessions/s1/proxy"))
        self.assertEqual(json.loads(kwargs["data"]), {"country": "fr", "rotate": True})

    def test_recording_returns_bytes(self) -> None:
        client, session = self._client([
            _FakeResponse(200, None, headers={"Content-Type": "video/mp4"}, content=b"\x00\x01mp4"),
        ])
        self.assertEqual(client.browser.recording("s1"), b"\x00\x01mp4")
        self.assertEqual(session.calls[0][1], "https://x.test/api/v1/browser/sessions/s1/recording")

    def test_profiles_crud(self) -> None:
        client, session = self._client([
            _FakeResponse(200, {"profiles": [{"id": "p1", "name": "n"}]}),
            _FakeResponse(201, {"id": "p2", "name": "shop"}),
            _FakeResponse(200, {"deleted": True}),
        ])
        self.assertEqual(client.browser.profiles(), [{"id": "p1", "name": "n"}])
        self.assertEqual(client.browser.create_profile("shop")["id"], "p2")
        self.assertEqual(client.browser.delete_profile("p2"), {"deleted": True})

        self.assertEqual(session.calls[0][:2], ("GET", "https://x.test/api/v1/browser/profiles"))
        self.assertEqual(session.calls[1][:2], ("POST", "https://x.test/api/v1/browser/profiles"))
        self.assertEqual(json.loads(session.calls[1][2]["data"]), {"name": "shop"})
        self.assertEqual(session.calls[2][:2], ("DELETE", "https://x.test/api/v1/browser/profiles/p2"))


class SerpTests(unittest.TestCase):
    def test_search_body_and_rates(self) -> None:
        session = _FakeSession([
            _FakeResponse(200, {"id": "r1", "results": [{"position": 1}]}),
            _FakeResponse(200, {"large_page_units": 2}),
        ])
        client = Eveses(api_key="k", base_url="https://x.test", session=session)

        res = client.serp.search("best vpn", type="news", country="us", num=20, no_cache=True)
        self.assertEqual(res["results"][0]["position"], 1)
        method, url, kwargs = session.calls[0]
        self.assertEqual((method, url), ("POST", "https://x.test/api/v1/serp/search"))
        self.assertEqual(json.loads(kwargs["data"]), {
            "q": "best vpn", "type": "news", "country": "us", "num": 20, "no_cache": True,
        })

        self.assertEqual(client.serp.rates()["large_page_units"], 2)
        self.assertEqual(session.calls[1][:2], ("GET", "https://x.test/api/v1/serp/rates"))


if __name__ == "__main__":
    unittest.main()
