"""
Cloud browser namespace. A real Chrome in the cloud: start a session, connect
Playwright / Puppeteer / any CDP client to ``websocket_url``, release it when
done. Billed per started minute (plus proxy traffic). Hits `/api/v1/browser/*`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List, Optional
from urllib.parse import quote

if TYPE_CHECKING:  # pragma: no cover
    from .client import Eveses


class Browser:
    def __init__(self, client: "Eveses") -> None:
        self._client = client

    def rates(self) -> Dict[str, Any]:
        """Per-minute and per-MB prices, limits and supported features."""
        return self._dict("GET", "/api/v1/browser/rates")

    def start(
        self,
        *,
        minutes: Optional[int] = None,
        use_proxy: Optional[bool] = None,
        proxy_country: Optional[str] = None,
        proxy_mb_limit: Optional[int] = None,
        proxy_url: Optional[str] = None,
        solve_captcha: Optional[bool] = None,
        block_ads: Optional[bool] = None,
        profile_id: Optional[str] = None,
        record: Optional[bool] = None,
        width: Optional[int] = None,
        height: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Start a browser. Only the options you pass are sent. Returns the session
        dict with ``id``, ``websocket_url`` (CDP) and ``live_view_url``.
        """
        opts = {
            "minutes": minutes,
            "use_proxy": use_proxy,
            "proxy_country": proxy_country,
            "proxy_mb_limit": proxy_mb_limit,
            "proxy_url": proxy_url,
            "solve_captcha": solve_captcha,
            "block_ads": block_ads,
            "profile_id": profile_id,
            "record": record,
            "width": width,
            "height": height,
        }
        body = {k: v for k, v in opts.items() if v is not None}
        return self._dict("POST", "/api/v1/browser/sessions", json_body=body)

    def list(self) -> List[Dict[str, Any]]:
        """Your latest browser sessions."""
        res = self._dict("GET", "/api/v1/browser/sessions")
        sessions = res.get("sessions")
        return sessions if isinstance(sessions, list) else []

    def release(self, id: str) -> Dict[str, Any]:
        """Stop a browser now and bill the minutes used. Safe to call twice."""
        return self._dict("POST", f"/api/v1/browser/sessions/{_q(id)}/release")

    def set_proxy(
        self,
        id: str,
        country: Optional[str] = None,
        rotate: Optional[bool] = None,
        off: Optional[bool] = None,
        proxy_mb_limit: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Change a running browser's proxy: new country, fresh IP, or go direct."""
        opts = {
            "country": country,
            "rotate": rotate,
            "off": off,
            "proxy_mb_limit": proxy_mb_limit,
        }
        body = {k: v for k, v in opts.items() if v is not None}
        return self._dict("POST", f"/api/v1/browser/sessions/{_q(id)}/proxy", json_body=body)

    def recording(self, id: str) -> bytes:
        """
        Download the mp4 of a session started with ``record=True``. Ready shortly
        after the session ends; raises EvesesNotFoundError until then.
        """
        res = self._client.request("GET", f"/api/v1/browser/sessions/{_q(id)}/recording", raw=True)
        return res if isinstance(res, bytes) else b""

    def profiles(self) -> List[Dict[str, Any]]:
        """Saved profiles (logins, cookies, storage kept between sessions)."""
        res = self._dict("GET", "/api/v1/browser/profiles")
        profiles = res.get("profiles")
        return profiles if isinstance(profiles, list) else []

    def create_profile(self, name: str) -> Dict[str, Any]:
        """Create a profile; pass its ``id`` as ``profile_id`` to ``start``."""
        return self._dict("POST", "/api/v1/browser/profiles", json_body={"name": name})

    def delete_profile(self, id: str) -> Dict[str, Any]:
        """Delete a profile and its stored logins for good."""
        return self._dict("DELETE", f"/api/v1/browser/profiles/{_q(id)}")

    def _dict(self, method: str, path: str, json_body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        res = self._client.request(method, path, json_body=json_body)
        return res if isinstance(res, dict) else {}


def _q(value: str) -> str:
    return quote(str(value), safe="")
