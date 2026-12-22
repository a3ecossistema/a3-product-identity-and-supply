# A3 — Product Identity and Supply

A demonstration that consumes the **public Open Food Facts API** and separates two things that are usually mixed in one table:

- **Product identity** — what the catalogue actually documents: barcode, name, brand, category, declared quantity, packaging, labels, manufacturing place, declared origin, countries of sale.
- **Economic information** — price, availability, producer margin, buyer need, logistics capacity, traded volume. None of it is in the catalogue, so in this demo every one of those fields stays `null` with the reason written next to it.

Version 0.1.0 · MIT (code) · Open Food Facts data under ODbL / CC BY-SA

## Why this exists

Most product datasets on the market blend a documented fact (a barcode, a category) with an inference (a price band, an origin claim, an availability signal). Once they sit in the same column, a reader cannot tell which is which. This demo keeps them apart by construction: identity fields are copied from the API response, economic fields are never filled by this code, and a product that is not in the catalogue is reported as "not found", not as a missing value to be guessed.

## What it measures, beyond one list of barcodes

`run_coverage.py` samples a whole category and counts, for each of the ten identity fields, how many products actually have it. It answers a question a single product cannot: **which fields does this catalogue simply not carry?**

Run on 2026-12-22, 50 products per category:

| Categoria | Produtos no catálogo | Completude média (OFF) | Campos mais fracos |
|---|---|---|---|
| `en:condensed-milks` | 364 | 0,774 | local de fabricação (0,18), origem (0,36), embalagem (0,54) |
| `en:soy-milks` | 1.878 | 0,878 | local de fabricação (0,44), origem (0,54), embalagem (0,82) |
| `en:fruit-juices` | 22.032 | 0,801 | local de fabricação (0,42), origem (0,46), embalagem (0,76) |

The same two fields are the weakest in every category: **manufacturing place and declared origin**. Barcode, name, brands, categories and countries are essentially always present. That is the practical lesson for anyone building on this catalogue: identity is reliable, provenance is not, so a supply demo must treat origin as a claim to be evidenced, not a field to be read.

## What it does

`run_demo.py` reads `data/barcodes.txt`, queries `https://world.openfoodfacts.org/api/v2/product/<barcode>.json` for each code with a fixed field list, and writes:

- `output/report.json` — one record per barcode, with `identity`, `economic`, `source` and `notes`.
- `output/report.md` — the same as a table, in Portuguese.

Each record also gets a computed **identity completeness**: how many of the ten identity fields the catalogue actually documents for that barcode, and which ones are missing.

## Run it

```bash
python3 run_demo.py                       # uses data/barcodes.txt
python3 run_demo.py my.txt                # any file with one barcode per line
python3 run_coverage.py                   # three default categories
python3 run_coverage.py en:soy-milks      # any Open Food Facts category tag
```

Python 3.10+, standard library only. No key, no account, no login.

## What the last run showed

Captured in `output/` on 2026-12-21 (America/Sao_Paulo):

- 7 barcodes requested, 6 found, 1 not found (`1234567890999`).
- Average identity completeness of the found products: **0.833**.
- Economic fields verified: **0** — by design, there is no price or supply source in this demo.
- The most common missing identity field was **manufacturing place** (5 of 6 products).
- One product's name is literally `2.0` (Nescau): the catalogue is edited by volunteers, so it carries real noise. The demo reports what is there instead of cleaning it silently.

## What it measures, beyond one list of barcodes

`run_coverage.py` samples a whole category and counts, for each of the ten identity fields, how many products actually have it. It answers a question a single product cannot: **which fields does this catalogue simply not carry?**

Run on 2026-12-22, 50 products per category:

| Categoria | Produtos no catálogo | Completude média (OFF) | Campos mais fracos |
|---|---|---|---|
| `en:condensed-milks` | 364 | 0,774 | local de fabricação (0,18), origem (0,36), embalagem (0,54) |
| `en:soy-milks` | 1.878 | 0,878 | local de fabricação (0,44), origem (0,54), embalagem (0,82) |
| `en:fruit-juices` | 22.032 | 0,801 | local de fabricação (0,42), origem (0,46), embalagem (0,76) |

The same two fields are the weakest in every category: **manufacturing place and declared origin**. Barcode, name, brands, categories and countries are essentially always present. That is the practical lesson for anyone building on this catalogue: identity is reliable, provenance is not, so a supply demo must treat origin as a claim to be evidenced, not a field to be read.

## What it does not do

- It does not write to Open Food Facts. No product, photo, category or edit was created.
- It does not scrape stores, prices or marketplaces.
- It does not claim any relationship with Open Food Facts, nor with any brand named in the output. Brands appear because they are in the public catalogue.
- It does not infer economic facts from identity fields.

## Layout

```
a3_off/client.py       API client, read-only, with polite spacing between calls
a3_off/model.py        identity vs economic split, completeness, failure records
a3_off/report.py       JSON and Markdown writers
a3_off/coverage.py     per-category documentation coverage
run_coverage.py        entry point for the coverage measurement
run_demo.py            entry point
data/barcodes.txt      the barcode list used in the last run
output/                the captured result of that run
docs/methodology.md    how the split works and what each field means
docs/limits.md         what this demo does not prove
docs/data-license.md   licensing of the code and of the data
```

## License

Code: MIT (`LICENSE`). Data returned by the API keeps its own license: ODbL for the database, CC BY-SA for individual contents. See `docs/data-license.md`.
