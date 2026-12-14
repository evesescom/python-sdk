"""
serp_search.py — Run a Search API query and print the results.

Run me
------
    pip install -e .                  # from sdk/python/
    export EVESES_API_KEY=sk_live_xxx # your sk_ token from the dashboard
    python examples/serp_search.py "best vpn for travel"

What it does
------------
1. Prints the per-request price for each result type.
2. Runs one search (billed per request; a request that fails upstream is free).
3. Prints position, title and URL of each result.
"""

from __future__ import annotations

import os
import sys

from eveses import Eveses, EvesesError

API_KEY = os.environ.get("EVESES_API_KEY", "sk_test_placeholder")


def main() -> None:
    query = " ".join(sys.argv[1:]) or "best vpn for travel"
    client = Eveses(api_key=API_KEY)
    try:
        print("prices (micro USD):", client.serp.rates().get("prices_micro_usd"))
        res = client.serp.search(query, country="us", lang="en", num=10)
    except EvesesError as e:
        print(f"Request failed: {e}")
        sys.exit(1)

    print(f"{res.get('type')} cached={res.get('cached')} cost={res.get('retail_micro_usd')} micro USD")
    for r in res.get("results", []):
        print(f"{r.get('position'):>3}. {r.get('title')}\n     {r.get('url')}")


if __name__ == "__main__":
    main()
