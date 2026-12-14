# Eveses Python SDK — examples

Seven runnable scripts that exercise the SDK end-to-end. They use only
stdlib + the SDK itself (which pulls in `requests`).

| File | What it shows |
| --- | --- |
| `quickstart.py` | Construct the client, check wallet balance, list services, buy ONE activation with an idempotency key. |
| `buy_and_poll.py` | Full activation lifecycle: create → poll SMS every 5s for 5 min → `finish()` (or `cancel()` on Ctrl-C / timeout). |
| `webhook_server.py` | Minimal `http.server` endpoint that verifies `X-Eveses-Signature` with `Webhooks.verify` and prints the parsed payload. |
| `marketplace.py` | Browse the marketplace: list filters + categories, then print catalog groups (grouped by attributes) with their `prices_cents`. Commented buy+reveal snippet. |
| `proxy_locations.py` | List residential proxy targeting, then drill into one country for its states/cities via `proxy.locations_detail`. |
| `cloud_browser.py` | Start a cloud browser (residential proxy, country, recording, saved profile), drive it with Playwright over CDP, release it, download the recording. |
| `serp_search.py` | Run a Search API query and print the organic results. |

## Prerequisites

```bash
# Install the SDK in editable mode from sdk/python/
pip install -e .

# Get a Sanctum API-key token (kind=api_key) from the Eveses dashboard.
export EVESES_API_KEY=sk_live_xxx

# For the webhook server only:
export EVESES_WEBHOOK_SECRET=whsec_xxx
```

Run any example with `python examples/<name>.py`.

For `cloud_browser.py` only the Playwright client library is needed:
`pip install playwright`. Do NOT run `playwright install chromium`: the browser
itself runs in the cloud.

```bash
pip install playwright
python examples/cloud_browser.py
python examples/serp_search.py "best vpn for travel"
```
