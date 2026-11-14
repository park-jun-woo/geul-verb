# wordnet-verb

A provisional 16-bit verb codebook for [GEUL](https://geul.org/), built from the 13,767 verb synsets of WordNet 3.0. Every verb gets one 16-bit code, and verbs close in meaning get close codes.

> **This is not a CC0 GEUL output.** The codebook contains material derived from WordNet 3.0 (synset names, lemmas, glosses, the hypernym hierarchy, verb frames), which is licensed under the WordNet 3.0 License, not CC0. Only the GEUL project's own additions (the codes, their order and the classification) are CC0, and the code is MIT. See [License](#license) and [NOTICE](NOTICE).
>
> It is a provisional edition. It is meant to be replaced by a codebook that does not use WordNet.

## Verb hierarchy

```
10 Primitives (top-level semantic categories)
 ├── BE          ├── PERCEIVE    ├── FEEL
 ├── THINK       ├── CHANGE      ├── CAUSE
 ├── MOVE        ├── COMMUNICATE ├── TRANSFER
 └── SOCIAL
  → 68 Sub-primitives
    → 559 roots (WordNet verbs without a hypernym)
      → 13,767 verbs (the roots and all their hyponyms)
```

## Code assignment

```
[Sub-primitive prefix, 4–8 bits][depth-first index within the Sub-primitive, 12–8 bits] = 16 bits
```

- Each Sub-primitive gets one prefix-aligned range. Sub-primitives with more verbs get shorter prefixes: 4 with 4 bits, 4 with 5, 8 with 6, 16 with 7 and 36 with 8. The table is [artifacts/json/primitive-map.json](artifacts/json/primitive-map.json).
- Within a range, each root's verb tree is numbered in depth-first pre-order: the root first, then its hyponyms. Close codes therefore mean close senses.
- All 13,767 codes are unique. They span `0x0000` (`change.v.01`) to `0xC302`; the gaps between ranges and `0xC400`–`0xFFFF` are unused.

| Sub-primitive | Prefix | Range start | Verbs |
|---|---|---|---|
| CHANGE-TRANSFORM | `0000` | `0x0000` | 3,063 |
| CAUSE-USE | `0001` | `0x1000` | 1,358 |
| MOVE-DISPLACE | `0010` | `0x2000` | 1,025 |
| MOVE-GO | `0011` | `0x3000` | 942 |
| … | | | |
| MOVE-FOLLOW | `11000011` | `0xC300` | 3 |

## Data format

The main output is [artifacts/verb_bits.json](artifacts/verb_bits.json): an object with `description`, `total_verbs`, `sub_primitive_counts` and `verbs`, a list of entries like this one:

```json
{
  "id": "accelerate.v.02",
  "definition": "cause to move faster",
  "root": "change.v.01",
  "sub_primitive": "CHANGE-TRANSFORM",
  "verb_code": "0000000000000001"
}
```

`id`, `definition` and `root` come from WordNet 3.0; `sub_primitive` and `verb_code` are ours.

## Contents

```
artifacts/
  verb_bits.json   final codebook: 16-bit codes of 13,767 verbs
  json/            intermediate outputs; primitive-map.json is the 68-prefix table
  codebook/        code lists per Primitive and per root (569 pages)
  verbtrees/       verb trees of the 559 roots
  classified/      verbs grouped by Primitive
  top/             top verbs per Primitive
  verbtop559/      classification of the 559 roots and bit maps
  factorize/       LLM-assisted semantic decomposition of verbs (experimental)
  scripts/         Python scripts and SQL schemas
files/docs/        design notes (Korean)
docs/              relation to GEUL encoding (Korean)
```

How the codes would be carried in GEUL records is not decided yet; see [docs/geul-encoding.md](docs/geul-encoding.md).

## Requirements

To rerun the scripts:

- Python 3.12 or later
- NLTK with the WordNet 3.0 corpus (`nltk.download("wordnet")`)
- PostgreSQL with the `ltree` extension (`artifacts/scripts/wordnet.sql`, `ltree.sql`); the scripts connect the libpq standard way (`~/.pgpass`, `PGHOST`/`PGPORT`/`PGDATABASE`/`PGUSER`, defaulting to `localhost:5432/geuldev` as `postgres`)
- `psycopg2`, `tqdm`; `google-genai` for the scripts in `artifacts/factorize/`

## Related repositories

| Repository | Description |
|---|---|
| [gogeul](https://github.com/geul-org/gogeul) | GEUL Go library and `geul` CLI |
| [sidx](https://github.com/geul-org/sidx) | SIDX: numbers that are close when meanings are close |

## License

This repository holds material under three licenses:

- **WordNet 3.0 License** (Princeton University) — everything derived from WordNet 3.0: synset names, lemmas, glosses, the hypernym hierarchy and verb frames. This is the case for `id`, `definition` and `root` in `artifacts/verb_bits.json` and for the files listed in [NOTICE](NOTICE). The full license text, copyright notice and disclaimer are in [NOTICE](NOTICE) and must accompany every copy of that material. CC0 does not apply to it. WordNet 3.0 Copyright 2006 by Princeton University. All rights reserved. Princeton University has not endorsed and is not affiliated with this project.
- **CC0 1.0** — the GEUL project's own work: the 16-bit codes and their assignment order, the 10 Primitives and 68 Sub-primitives, the selection and grouping of the 559 roots, and the documents. The split between the licenses is set out in [NOTICE](NOTICE).
- **MIT License** — the code (scripts). [LICENSE](LICENSE) holds the MIT text, so GitHub labels the repository MIT; that label covers only the code.

Where a file mixes WordNet and our data, CC0 covers only our part and the whole file must carry the WordNet notice.
