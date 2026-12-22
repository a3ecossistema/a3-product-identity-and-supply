"""Writes the demonstration report as JSON and Markdown."""
from __future__ import annotations

import json
import pathlib


def write(records: list[dict], summary: dict, out_dir: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "report.json"
    md_path = out_dir / "report.md"

    json_path.write_text(
        json.dumps({"summary": summary, "products": records}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# A3 — Identidade de produto e oferta (demonstração)",
        "",
        "Fonte da identidade: Open Food Facts, API pública, consulta somente de leitura.",
        "Campos econômicos: nenhum foi verificado, e todos aparecem nulos de propósito.",
        "",
        f"- Produtos pedidos: {summary['products_requested']}",
        f"- Encontrados no catálogo: {summary['products_found']}",
        f"- Não encontrados: {summary['products_not_found']}",
        f"- Completude média dos campos de identidade: {summary['average_identity_completeness']}",
        f"- Campos econômicos verificados: {summary['economic_fields_verified']}",
        "",
        "## Produtos",
        "",
        "| Código | Nome | Marca | Categoria | Campos de identidade | Faltando |",
        "|---|---|---|---|---|---|",
    ]
    for record in records:
        ident = record["identity"]
        if not record["found_in_catalogue"]:
            lines.append(f"| {record['barcode']} | — não encontrado — | | | 0/{record['identity_total_fields']} | todos |")
            continue
        lines.append(
            "| {code} | {name} | {brand} | {cat} | {have}/{total} | {missing} |".format(
                code=ident["barcode"],
                name=(ident["name"] or "").replace("|", "/"),
                brand=(ident["brands"] or "").replace("|", "/"),
                cat=(ident["categories"] or "").replace("|", "/")[:60],
                have=record["identity_documented_fields"],
                total=record["identity_total_fields"],
                missing=", ".join(record["missing_identity_fields"]) or "—",
            )
        )
    lines += [
        "",
        "## O que esta demonstração não faz",
        "",
        "- Não escreve no catálogo do Open Food Facts. Nenhum registro foi criado ou alterado.",
        "- Não infere preço, oferta, margem, demanda ou logística a partir da descrição do produto.",
        "- Não afirma vínculo com nenhuma marca citada. As marcas aparecem porque estão no catálogo público.",
        "",
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return json_path, md_path
