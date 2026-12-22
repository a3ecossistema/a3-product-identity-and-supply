"""Separates what Open Food Facts documents from what it does not.

The rule of this module: a field is either *documented* (it came from the API
response and is attributed to that source) or *unverified* (nobody has provided
evidence, so the value stays null and the reason is written down). Nothing in
between, and no inference from one to the other.
"""
from __future__ import annotations

IDENTITY_FIELDS = [
    ("barcode", "Código de barras"),
    ("name", "Nome do produto"),
    ("brands", "Marca(s)"),
    ("categories", "Categoria"),
    ("quantity", "Quantidade declarada"),
    ("packaging", "Embalagem"),
    ("labels", "Selos e rótulos"),
    ("manufacturing_places", "Local de fabricação"),
    ("origins", "Origem declarada"),
    ("countries", "Países de venda"),
]

ECONOMIC_FIELDS = [
    ("price", "Preço praticado", "Nenhuma fonte de preço consultada nesta demonstração."),
    ("availability", "Disponibilidade de oferta", "O catálogo descreve o produto, não estoque nem oferta."),
    ("producer_margin", "Margem do produtor", "Não existe no catálogo e não pode ser deduzida dele."),
    ("buyer_need", "Necessidade de comprador", "Nenhuma demanda real foi consultada."),
    ("logistics_capacity", "Capacidade logística", "Não consta no catálogo."),
    ("volume_traded", "Volume negociado", "Não consta no catálogo."),
]


def _first(raw: dict, keys: list[str]):
    for key in keys:
        value = raw.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
        if isinstance(value, list) and value:
            return ", ".join(str(v) for v in value)
    return None


def split_product(raw_response: dict) -> dict:
    """Turn one API response into {identity, documented, missing, economic, source}."""
    product = raw_response.get("product") or {}
    found = raw_response.get("status") == 1 and bool(product)

    identity = {
        "barcode": raw_response.get("code") or product.get("code"),
        "name": _first(product, ["product_name_pt", "product_name", "generic_name_pt"]),
        "brands": _first(product, ["brands"]),
        "categories": _first(product, ["categories"]),
        "quantity": _first(product, ["quantity"]),
        "packaging": _first(product, ["packaging"]),
        "labels": _first(product, ["labels"]),
        "manufacturing_places": _first(product, ["manufacturing_places"]),
        "origins": _first(product, ["origins"]),
        "countries": _first(product, ["countries"]),
    }

    documented = {key: value for key, value in identity.items() if value}
    missing = [label for key, label in IDENTITY_FIELDS if not identity.get(key)]

    economic = {}
    for key, label, reason in ECONOMIC_FIELDS:
        economic[key] = {"label": label, "value": None, "status": "não verificado", "reason": reason}

    return {
        "barcode": identity["barcode"],
        "found_in_catalogue": found,
        "identity": identity,
        "identity_documented_fields": len(documented),
        "identity_total_fields": len(IDENTITY_FIELDS),
        "identity_completeness": round(len(documented) / len(IDENTITY_FIELDS), 3),
        "missing_identity_fields": missing,
        "open_food_facts_completeness": product.get("completeness"),
        "last_modified": product.get("last_modified_t"),
        "economic": economic,
        "source": {
            "catalogue": "Open Food Facts",
            "url": raw_response.get("_source_url"),
            "fetched_at": raw_response.get("_fetched_at"),
            "license": "Open Database License (ODbL) for the database, CC BY-SA for individual contents",
        },
        "notes": (
            "Produto ausente do catálogo no momento da consulta. Ausência de registro não prova "
            "que o produto não exista: significa que ninguém o documentou ainda."
            if not found else
            "Identidade vem do catálogo público. Os campos econômicos permanecem nulos porque "
            "nenhuma fonte os sustenta."
        ),
    }


def summarise(records: list[dict]) -> dict:
    found = [r for r in records if r["found_in_catalogue"]]
    return {
        "products_requested": len(records),
        "products_found": len(found),
        "products_not_found": len(records) - len(found),
        "average_identity_completeness": (
            round(sum(r["identity_completeness"] for r in found) / len(found), 3) if found else None
        ),
        "economic_fields_verified": sum(
            1 for r in records for field in r["economic"].values() if field["value"] is not None
        ),
    }


def failed_record(barcode: str, reason: str) -> dict:
    """A fetch that did not produce a product is recorded as a failure, not as absence."""
    economic = {
        key: {"label": label, "value": None, "status": "não verificado", "reason": reason_text}
        for key, label, reason_text in ECONOMIC_FIELDS
    }
    return {
        "barcode": barcode,
        "found_in_catalogue": False,
        "identity": {key: None for key, _ in IDENTITY_FIELDS},
        "identity_documented_fields": 0,
        "identity_total_fields": len(IDENTITY_FIELDS),
        "identity_completeness": 0.0,
        "missing_identity_fields": [label for _, label in IDENTITY_FIELDS],
        "open_food_facts_completeness": None,
        "last_modified": None,
        "economic": economic,
        "source": {"catalogue": "Open Food Facts", "url": None, "fetched_at": None},
        "notes": f"Consulta não concluída: {reason}. Isso não diz nada sobre o produto.",
    }
