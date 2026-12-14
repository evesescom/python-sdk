"""
cloud_browser.py — Drive a cloud browser with Playwright, record it, use a profile.

Run me
------
    pip install -e .                  # from sdk/python/
    pip install playwright            # client library only
    export EVESES_API_KEY=sk_live_xxx # your sk_ token from the dashboard
    python examples/cloud_browser.py

Do NOT run `playwright install chromium`: the browser runs in the cloud, you
only connect to it over CDP.

What it does
------------
1. Creates a saved profile (keeps logins/cookies between sessions).
2. Starts a browser with a residential proxy in Germany, recording on.
3. Connects Playwright to `websocket_url`, opens a page, prints its title.
4. Releases the browser in `finally` (billing stops, unused prepaid time returns).
5. Downloads the recording (ready shortly after the end, so it retries on 404).
6. Deletes the profile.

Billing note
------------
Billed per started minute plus proxy traffic, from the wallet.
"""

from __future__ import annotations

import os
import sys
import time

from playwright.sync_api import sync_playwright

from eveses import Eveses, EvesesError, EvesesNotFoundError

API_KEY = os.environ.get("EVESES_API_KEY", "sk_test_placeholder")


def download_recording(client: Eveses, session_id: str, path: str) -> bool:
    for _ in range(10):
        try:
            data = client.browser.recording(session_id)
        except EvesesNotFoundError:
            time.sleep(3)
            continue
        with open(path, "wb") as f:
            f.write(data)
        return True
    return False


def main() -> None:
    client = Eveses(api_key=API_KEY)
    profile = None
    session = None
    try:
        profile = client.browser.create_profile("example profile")
        session = client.browser.start(
            minutes=5,
            use_proxy=True,
            proxy_country="de",
            record=True,
            profile_id=profile["id"],
        )
        print("session:", session["id"], "live view:", session.get("live_view_url"))

        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(session["websocket_url"])
            context = browser.contexts[0] if browser.contexts else browser.new_context()
            page = context.pages[0] if context.pages else context.new_page()
            page.goto("https://example.com")
            print("title:", page.title())
    except EvesesError as e:
        print(f"Request failed: {e}")
        sys.exit(1)
    finally:
        if session:
            done = client.browser.release(session["id"])
            print("released:", done.get("minutes_billed"), "min billed")
            if download_recording(client, session["id"], "session.mp4"):
                print("recording saved to session.mp4")
            else:
                print("recording not ready yet; try client.browser.recording(id) later")
        if profile:
            client.browser.delete_profile(profile["id"])


if __name__ == "__main__":
    main()
