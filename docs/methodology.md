# Methodology

## The split

Two dictionaries, filled by two different rules.

### Identity (filled from the API response)

| Field | API source | Meaning |
|---|---|---|
| `barcode` | `code` | The code the query used |
| `name` | `product_name_pt`, `product_name`, `generic_name_pt` | Portuguese name preferred, then any language |
| `brands` | `brands` | Brand list as the catalogue stores it |
| `categories` | `categories` | Category path as stored (not normalised) |
| `quantity` | `quantity` | Declared quantity, free text |
| `packaging` | `packaging` | Packaging description |
| `labels` | `labels` | Certifications and seals declared on the pack |
| `manufacturing_places` | `manufacturing_places` | Where it is made, when someone recorded it |
| `origins` | `origins` | Declared origin, free text |
| `countries` | `countries` | Countries where it is sold per the catalogue |

Nothing is normalised, translated or corrected. If the catalogue says `2.0`, the report says `2.0`.

### Economic (never filled)

`price`, `availability`, `producer_margin`, `buyer_need`, `logistics_capacity`, `volume_traded` — each one carries `value: null`, `status: "não verificado"` and a one-line reason. The code has no path that assigns a value to any of them.

That is the point: the shape of the output makes it obvious which half is evidence and which half is empty.

## Completeness

`identity_completeness = documented identity fields / 10`, rounded to three decimals. It measures the catalogue's documentation, not the product's quality. A product with 10/10 can still be wrong; a product with 4/10 is not a bad product, it is a thin record.

`open_food_facts_completeness` is the catalogue's own completeness score, kept separate so the two are never confused.

## Absence vs failure

Three different outcomes, kept apart:

- **Found** — the API returned `status: 1` with a product.
- **Not found** — the API returned `status: 0`. The product is not documented. This does not prove it does not exist.
- **Fetch failed** — rate limit, network or parse error. `failed_record` writes the reason. This says nothing about the product at all.

## Etiquette

One request per barcode, 1.5 s apart, fixed `User-Agent` with contact, read-only. No bulk crawling, no writes, no scraping of images beyond the single field list.


## Coverage measurement

`a3_off/coverage.py` samples the first 50 products of a category (not a random sample; stated as a limitation) and counts presence per identity field. Two rules keep it honest:

- Presence means a non-empty value in the catalogue, nothing more. It does not mean the value is correct.
- A category with no products returns a rate of `None`, not `0.0`, so "nobody documented this" is never confused with "nobody filled this field".
