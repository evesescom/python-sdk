"""
Search API namespace. Live Google results as JSON (search, news, images,
places), billed per request from the wallet. Hits `/api/v1/serp/*`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, Optional

if TYPE_CHECKING:  # pragma: no cover
    from .client import Eveses


class Serp:
    def __init__(self, client: "Eveses") -> None:
        self._client = client

    def rates(self) -> Dict[str, Any]:
        """Per-request prices by result type, large-page multiplier, cache window."""
        res = self._client.request("GET", "/api/v1/serp/rates")
        return res if isinstance(res, dict) else {}

    def search(
        self,
        q: str,
        *,
        type: Optional[str] = None,
        country: Optional[str] = None,
        lang: Optional[str] = None,
        location: Optional[str] = None,
        num: Optional[int] = None,
        page: Optional[int] = None,
        no_cache: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Run a search. ``type`` is search | news | images | places (default search).
        Only the options you pass are sent.
        """
        opts = {
            "type": type,
            "country": country,
            "lang": lang,
            "location": location,
            "num": num,
            "page": page,
            "no_cache": no_cache,
        }
        body: Dict[str, Any] = {"q": q}
        body.update({k: v for k, v in opts.items() if v is not None})
        res = self._client.request("POST", "/api/v1/serp/search", json_body=body)
        return res if isinstance(res, dict) else {}

    def usage(
        self,
        *,
        type: Optional[str] = None,
        cursor: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Billed searches, newest first (``data``), with request counts and spend
        for today and the last 30 days (``summary``). Page with
        ``meta["next_cursor"]``. The query text is not stored, so it is not listed.
        """
        params: Dict[str, Any] = {}
        if type is not None:
            params["type"] = type
        if cursor is not None:
            params["cursor"] = cursor
        if limit is not None:
            params["limit"] = limit
        res = self._client.request("GET", "/api/v1/serp/usage", params=params or None)
        return res if isinstance(res, dict) else {}
