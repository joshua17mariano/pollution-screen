# Build 5j2 cached matching validation

## V1. Cards with symbols

The saved file passed its SHA-256 check. Its 10,400 rows were decoded using the field names in the header and compared row for row with the production parser. The file stores CIKs as integers. Separate integer and 10-digit zero-padded string lookups agreed for all 382 cards.

Of 364 cards with symbols, 363 CIKs were present. The national-exchange symbol sets matched exactly for 357. The mismatch counts were 1 CIK absent, 6 with different symbols, 0 with only non-national exchanges, and 0 other.

Five differences reflect the four-symbol cap. The sixth card has a symbol absent from its eligible file set. No missed CIK was attributable to formatting or column order.

## V2. Cards with no symbol

Anonymous ranks are by decreasing card revenue. First-word matches compare the first word of each name case-insensitively and require a different CIK. A dash indicates no rows.

| Revenue ranks | Count | Same CIK, both forms | Different-CIK first-word match |
| --- | ---: | --- | --- |
| 1–6, 8–10, 13, 15, 17 | 12 | No | No |
| 7 | 1 | No | Yes, NYSE |
| 11, 14 | 2 | Yes, OTC | No |
| 12, 16 | 2 | No | Yes, NYSE and OTC |
| 18 | 1 | No | Yes, Nasdaq and OTC |

Highest revenue among the 18 was **EXXON MOBIL CORP**, CIK **0000034088**. The saved file has zero rows matching its CIK or name. A separate search found no SEC name containing its first word anywhere.

## V3. Result

The absent CIK rate for the mapped cards was 1/364 (0.27%), with zero parser-related misses. The rerun condition was not met. The zero-gain result stands for this saved file. Cards, site data, and archives were unchanged. No requests were made.
