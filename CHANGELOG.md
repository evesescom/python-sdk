# Changelog — eveses (PyPI)

All notable changes to this SDK. Versions follow the API's own
[changelog](https://eveses.com/changelog/api); the SDK version and the API
version are deliberately not the same number.

## Unreleased

### Fixed

- `numbers.batch()` sends `items`, as the API expects.

## 0.9.0

### Added

- `serp.usage()` — billed searches, newest first, with request counts and
  spend for today and the last 30 days (`GET /api/v1/serp/usage`). Filter by
  `type`, page with `meta["next_cursor"]`.

## 0.8.0

### Added

- `browser` module: cloud browser (`/api/v1/browser/*`): `rates()`, `start()`,
  `list()`, `release()`, `set_proxy()`, `recording()`, `profiles()`,
  `create_profile()`, `delete_profile()`. Connect Playwright, Puppeteer or any
  CDP client to the session's `websocket_url`.
- `serp` module: Search API (`/api/v1/serp/*`): `rates()`, `search()` for
  search, news, images and places results.

## 0.7.3

### Added

- `proxy.quotas()` — `GET /api/v1/proxy/quotas`, in step with the other SDKs.

## 0.7.2

### Fixed

- `eveses.__version__` and the default `User-Agent` still said 0.7.0 in the
  0.7.1 release; both now match the package version. All four SDKs report the same version again.

## 0.7.1

### Changed

- Default base URL is now `https://api.eveses.com` (was `https://api.eveses.io`,
  a domain that was never ours). Pass `base_url` explicitly to target another host.

## 0.7.0

### Added

- **Billing.** `client.billing` covers the invoicing surface: read and update the billing
  profile, list, create, fetch and cancel invoices, download an invoice as a
  PDF, and raise an invoice against a deposit that has already settled.
- **Binary responses.** Downloading an invoice PDF returns bytes, not text.
  `request(raw=True)` returns `bytes` instead of a decoded body.

## 0.6.0

### Added

- **Proxy paid extras.** `extra_requirements` (and its display labels) are
  carried on both the proxy quote and the proxy purchase, so an add-on a
  buyer paid for reaches the supplier instead of being dropped in transit.

## 0.5.1

### Changed

- README documents the marketplace module.

## 0.5.0

### Added

- **Marketplace module** — catalogue, quote, buy, orders, and credential reveal.
- **Proxy per-country geo drill-down** — state, city and ISP under a country.

## 0.4.0

### Changed

- **Moved to the `/api/v1` surface.** The `/api/account/*` prefix is gone.
- The numbers modules were merged into one.

### Added

- `orders`, `pricing`, `quotas` and account endpoints.

### Removed

- **Fingerprints**, withdrawn from the product with no replacement.

## 0.3.0

### Added

- Proxy, web-unblocker, emails, trial and captcha modules.
