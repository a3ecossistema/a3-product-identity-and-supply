"""Measures how well a product category is documented in Open Food Facts.

Answers one question with numbers: of the ten identity fields this project cares
about, how many are present across the products of a category, and which ones are
missing most often. It measures the catalogue's documentation, not the products.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request

from .client import USER_AGENT
from .model import IDENTITY_FIELDS

SEARCH_ROOT = "https://world.openfoodfacts.org/api/v2/search"
SEARCH_FIELDS = ["code", "product_name", "product_name_pt", "generic_name_pt", "brands",
                 "categories", "quantity", "packaging", "labels", "origins",
                 "manufacturing_places", "countries", "completeness", "last_modified_t"]

FIELD_KEYS = {
    "barcode": ["code"],
    "name": ["product_name_pt", "product_name", "generic_name_pt"],
    "brands": ["brands"],
    "categories": ["categories"],
    "quantity": ["quantity"],
    "packaging": ["packaging"],
    "labels": ["labels"],
    "manufacturing_places": ["manufacturing_places"],
    "origins": ["origins"],
    "countries": ["countries"],
}


def fetch_category(category_tag: str, page_size: int = 50, timeout: int = 25, retries: int = 3) -> dict:
    query = urllib.parse.urlencode({
        "categories_tags": category_tag,
        "fields": ",".join(SEARCH_FIELDS),
        "page_size": str(page_size),
    })
    url = f"{SEARCH_ROOT}?{query}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    payload = None
    last_error = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
            break
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
            last_error = error
            time.sleep(3 * (attempt + 1))
    if payload is None:
        raise RuntimeError(f"could not fetch category {category_tag}: {last_error}")
    payload["_fetched_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    payload["_source_url"] = SEARCH_ROOT
    payload["_query"] = query
    return payload


def _present(product: dict, keys: list[str]) -> bool:
    for key in keys:
        value = product.get(key)
        if isinstance(value, str) and value.strip():
            return True
        if isinstance(value, list) and value:
            return True
    return False


def measure(payload: dict, category_tag: str) -> dict:
    products = payload.get("products", [])
    total = len(products)
    per_field = {}
    for field_key, _label in IDENTITY_FIELDS:
        present = sum(1 for p in products if _present(p, FIELD_KEYS[field_key]))
        per_field[field_key] = {
            "present": present,
            "rate": round(present / total, 3) if total else None,
        }
    scores = [p.get("completeness") for p in products if isinstance(p.get("completeness"), (int, float))]
    ranked = sorted(per_field.items(), key=lambda item: (item[1]["rate"] if item[1]["rate"] is not None else 1))
    return {
        "category_tag": category_tag,
        "products_sampled": total,
        "catalogue_total_reported": payload.get("count"),
        "fetched_at": payload.get("_fetched_at"),
        "source_url": payload.get("_source_url"),
        "query": payload.get("_query"),
        "fields": per_field,
        "weakest_fields": [{"field": k, "rate": v["rate"]} for k, v in ranked[:3]],
        "strongest_fields": [{"field": k, "rate": v["rate"]} for k, v in ranked[-3:][::-1]],
        "open_food_facts_completeness_mean": round(sum(scores) / len(scores), 3) if scores else None,
        "note": (
            "Amostra dos primeiros produtos devolvidos pela busca, não uma amostra aleatória. "
            "Mede documentação do catálogo, não qualidade do produto."
        ),
    }


def write_report(results: list[dict], out_dir) -> tuple:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "coverage.json"
    md_path = out_dir / "coverage.md"
    json_path.write_text(json.dumps({"categories": results}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = [
        "# Cobertura de identidade por categoria (Open Food Facts)",
        "",
        "Mede quantos dos dez campos de identidade estão documentados nos produtos de uma categoria.",
        "Amostra = primeiros produtos devolvidos pela busca, não amostra aleatória.",
        "",
    ]
    for result in results:
        lines += [
            f"## {result['category_tag']}",
            "",
            f"- Produtos na amostra: {result['products_sampled']} (catálogo reporta {result['catalogue_total_reported']})",
            f"- Completude média do próprio catálogo: {result['open_food_facts_completeness_mean']}",
            f"- Campos mais fracos: " + ", ".join(f"{w['field']} ({w['rate']})" for w in result["weakest_fields"]),
            f"- Campos mais fortes: " + ", ".join(f"{s['field']} ({s['rate']})" for s in result["strongest_fields"]),
            "",
            "| Campo | Presentes | Taxa |",
            "|---|---|---|",
        ]
        for field_key, value in result["fields"].items():
            lines.append(f"| {field_key} | {value['present']}/{result['products_sampled']} | {value['rate']} |")
        lines.append("")
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return json_path, md_path
