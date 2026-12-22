"""Minimal client for the public Open Food Facts API.

Read-only. No key, no account, no write to the catalogue.
Documentation: https://openfoodfacts.github.io/openfoodfacts-server/api/
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request

API_ROOT = "https://world.openfoodfacts.org/api/v2/product"
USER_AGENT = "A3-Product-Identity-Demo/0.1 (contact: pablomiguelaquinosilva@gmail.com)"

FIELDS = [
    "code", "product_name", "product_name_pt", "generic_name_pt", "brands", "brand_owner",
    "categories", "categories_tags", "quantity", "packaging", "labels", "origins",
    "manufacturing_places", "countries", "countries_tags", "states_tags", "completeness",
    "last_modified_t", "nutriscore_grade", "nova_group", "image_url",
]


def fetch_product(barcode: str, timeout: int = 20, retries: int = 2) -> dict:
    """Return the raw API response for one barcode.

    A status of 0 with status_verbose 'product not found' is a real answer from
    the API, not an error: it means nobody has documented that barcode yet.
    """
    query = urllib.parse.urlencode({"fields": ",".join(FIELDS)})
    url = f"{API_ROOT}/{urllib.parse.quote(barcode)}.json?{query}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    last_error = None
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
                if payload.get("error") == "rate_limited":
                    raise RuntimeError("rate limited by the API; wait and retry")
                payload["_fetched_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                payload["_source_url"] = url.split("?")[0]
                return payload
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
            last_error = error
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"could not fetch {barcode}: {last_error}")
