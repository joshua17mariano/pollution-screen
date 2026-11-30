# Signal design review

Covers the December 31 formations from 2011 through 2025. Each displayed year is the formation year unless the header says reporting year. The active choices are USD-only M2 with primary grouping, strict M3, and the 0-day M4 baseline.

## S1. Currency

### Matched non-USD revenue

Blank fields mark a subtotal or the grand total. Years absent from the table have zero non-USD matches. Distinct issuer counts are recomputed at each level. [Full CSV](../../outputs/s1_currency_coverage.csv)

| Currency | Reporting year | Issuer-years | Issuers |
| --- | --- | --- | --- |
| CAD |  | 1 | 1 |
| CAD | 2022 | 1 | 1 |
|  |  | 1 | 1 |

### Effect on M2 eligibility

Counts are before the group-size minimum. The change is USD-only minus currencies as reported. [Full CSV](../../outputs/s1_currency_eligibility.csv)

| Formation | As reported | USD only | Change |
| --- | --- | --- | --- |
| 2011 | 277 | 277 | 0 |
| 2012 | 397 | 397 | 0 |
| 2013 | 400 | 400 | 0 |
| 2014 | 413 | 413 | 0 |
| 2015 | 408 | 408 | 0 |
| 2016 | 409 | 409 | 0 |
| 2017 | 403 | 403 | 0 |
| 2018 | 398 | 398 | 0 |
| 2019 | 484 | 484 | 0 |
| 2020 | 483 | 483 | 0 |
| 2021 | 473 | 473 | 0 |
| 2022 | 481 | 481 | 0 |
| 2023 | 474 | 473 | -1 |
| 2024 | 468 | 468 | 0 |
| 2025 | 464 | 464 | 0 |

## S2. M2 grouping

### Used groups and issuer coverage

Groups with 10 or 11 issuers form halves. Groups with 12 or more form terciles. [Full CSV](../../outputs/s2_grouping_summary.csv)

| Formation | Grouping | Used groups | In used groups | Outside used groups | Tercile groups | Half groups |
| --- | --- | --- | --- | --- | --- | --- |
| 2011 | division_merge | 11 | 262 | 15 | 10 | 1 |
| 2011 | primary | 9 | 222 | 55 | 8 | 1 |
| 2012 | division_merge | 13 | 380 | 17 | 13 | 0 |
| 2012 | primary | 10 | 313 | 84 | 10 | 0 |
| 2013 | division_merge | 13 | 385 | 15 | 13 | 0 |
| 2013 | primary | 10 | 318 | 82 | 10 | 0 |
| 2014 | division_merge | 14 | 390 | 23 | 11 | 3 |
| 2014 | primary | 12 | 342 | 71 | 9 | 3 |
| 2015 | division_merge | 13 | 385 | 23 | 12 | 1 |
| 2015 | primary | 11 | 332 | 76 | 10 | 1 |
| 2016 | division_merge | 14 | 385 | 24 | 12 | 2 |
| 2016 | primary | 12 | 340 | 69 | 10 | 2 |
| 2017 | division_merge | 13 | 375 | 28 | 12 | 1 |
| 2017 | primary | 11 | 323 | 80 | 10 | 1 |
| 2018 | division_merge | 12 | 365 | 33 | 11 | 1 |
| 2018 | primary | 11 | 327 | 71 | 10 | 1 |
| 2019 | division_merge | 15 | 458 | 26 | 15 | 0 |
| 2019 | primary | 13 | 415 | 69 | 13 | 0 |
| 2020 | division_merge | 15 | 459 | 24 | 15 | 0 |
| 2020 | primary | 13 | 415 | 68 | 13 | 0 |
| 2021 | division_merge | 15 | 445 | 28 | 15 | 0 |
| 2021 | primary | 13 | 404 | 69 | 13 | 0 |
| 2022 | division_merge | 15 | 449 | 32 | 14 | 1 |
| 2022 | primary | 13 | 407 | 74 | 12 | 1 |
| 2023 | division_merge | 14 | 443 | 30 | 13 | 1 |
| 2023 | primary | 12 | 392 | 81 | 11 | 1 |
| 2024 | division_merge | 14 | 438 | 30 | 12 | 2 |
| 2024 | primary | 12 | 386 | 82 | 10 | 2 |
| 2025 | division_merge | 14 | 434 | 30 | 12 | 2 |
| 2025 | primary | 12 | 382 | 82 | 10 | 2 |

### Division pools and components

Each pool shows the division, its eligible issuer count in parentheses, and each component as SIC=count. Pools with fewer than 10 issuers remain outside. Existing groups of 10 or more keep their original SIC group. [OSHA SIC Manual](https://www.osha.gov/data/sic-manual) [Full CSV](../../outputs/s2_merged_groups.csv)

| Formation | Used pools | Unused pools |
| --- | --- | --- |
| 2011 | B (14) [10=2 12=4 13=6 14=2], D (26) [21=4 25=3 26=8 29=4 30=4 32=3] | F (7) [50=3 51=4], G (2) [52=1 54=1], H (4) [63=1 67=3], I (2) [73=1 89=1] |
| 2012 | B (16) [10=2 12=5 13=6 14=3], D (38) [21=4 24=4 25=6 27=2 29=4 30=9 32=6 39=3], F (13) [50=4 51=9] | E (2) [44=1 46=1], G (3) [52=1 54=1 55=1], H (7) [62=1 63=1 65=2 67=3], I (3) [73=2 89=1] |
| 2013 | B (15) [10=2 12=5 13=5 14=3], D (40) [21=4 24=6 25=6 27=2 29=5 30=8 32=6 39=3], F (12) [50=4 51=8] | E (3) [44=1 45=1 46=1], G (2) [52=1 55=1], H (5) [63=1 65=2 67=2], I (3) [73=2 89=1] |
| 2014 | B (16) [10=3 12=5 13=5 14=3], D (32) [21=4 24=6 25=5 27=2 29=7 31=1 32=4 39=3] | C (3) [16=1 17=2], E (3) [44=1 45=1 46=1], G (2) [52=1 55=1], H (7) [62=1 63=1 65=2 67=3], I (3) [73=2 89=1] |
| 2015 | B (17) [10=4 12=4 13=5 14=4], D (36) [21=4 24=4 25=4 27=2 29=7 30=9 32=4 39=2] | C (3) [16=1 17=2], E (3) [44=1 45=1 46=1], G (2) [52=1 55=1], H (6) [62=1 63=1 65=2 67=2], I (4) [73=2 87=1 89=1] |
| 2016 | B (14) [10=3 12=4 13=4 14=3], D (31) [21=3 24=5 25=6 27=2 29=7 31=1 32=4 39=3] | C (3) [16=1 17=2], E (3) [44=1 45=1 46=1], G (2) [52=1 55=1], H (5) [62=1 63=1 65=1 67=2], I (5) [73=3 87=1 89=1] |
| 2017 | B (12) [10=3 12=2 13=4 14=3], D (40) [21=3 24=4 25=6 26=9 27=3 29=8 31=1 32=4 39=2] | C (5) [16=1 17=4], E (3) [44=1 45=1 46=1], G (2) [52=1 59=1], H (5) [62=1 63=1 65=1 67=2], I (6) [73=3 82=1 87=1 89=1] |
| 2018 | D (38) [21=2 24=3 25=7 26=9 27=3 29=8 32=3 39=3] | B (9) [10=2 12=1 13=4 14=2], C (4) [16=1 17=3], E (4) [44=1 45=1 46=1 47=1], G (2) [52=1 53=1], H (4) [62=1 63=1 67=2], I (4) [73=2 82=1 89=1] |
| 2019 | B (12) [10=3 12=1 13=4 14=4], D (31) [21=2 22=1 24=5 25=8 27=3 32=7 39=5] | C (4) [16=2 17=2], E (5) [44=1 45=1 46=3], G (3) [52=1 53=1 54=1], H (4) [62=1 63=1 67=2], I (5) [73=3 82=1 89=1] |
| 2020 | B (14) [10=5 12=2 13=3 14=4], D (30) [21=2 22=1 24=5 25=7 27=3 32=6 39=6] | C (3) [16=1 17=2], E (2) [45=1 46=1], G (3) [52=1 53=1 54=1], H (4) [62=1 63=1 67=2], I (5) [73=3 82=1 89=1] |
| 2021 | B (14) [10=5 12=2 13=3 14=4], D (27) [21=2 22=1 24=6 25=6 27=1 32=5 39=6] | C (4) [16=2 17=2], E (4) [44=2 45=1 46=1], G (3) [52=1 53=1 54=1], H (4) [62=1 63=1 67=2], I (5) [73=3 82=1 89=1] |
| 2022 | B (14) [10=6 12=1 13=3 14=4], D (28) [21=2 22=1 24=6 25=7 27=1 32=5 39=6] | C (4) [16=2 17=2], E (4) [44=1 45=1 46=2], G (4) [52=1 53=2 54=1], H (4) [62=1 63=1 67=2], I (7) [73=5 82=1 89=1] |
| 2023 | B (16) [10=6 13=6 14=4], D (35) [21=2 22=1 24=6 25=8 27=1 30=9 32=4 39=4] | C (4) [16=2 17=2], E (3) [45=1 46=2], G (4) [52=1 53=2 54=1], H (3) [63=1 67=2], I (7) [73=4 80=1 82=1 89=1] |
| 2024 | B (18) [10=6 12=1 13=7 14=4], D (34) [21=2 22=1 24=6 25=7 27=1 30=9 32=4 39=4] | C (5) [16=2 17=3], E (3) [45=1 46=2], G (4) [52=1 53=2 54=1], H (3) [63=1 67=2], I (7) [73=4 80=1 82=1 89=1] |
| 2025 | B (20) [10=6 12=1 13=8 14=5], D (32) [21=1 22=1 24=5 25=7 27=1 30=9 32=4 39=4] | C (5) [16=3 17=2], E (3) [45=1 46=2], G (4) [52=1 53=2 54=1], H (4) [63=1 65=1 67=2], I (7) [73=4 80=1 82=1 89=1] |

## S3. M3 cohorts

### Eligible same-plant cohorts

Both scenarios require the same resolved issuer for each of six consecutive reporting years and at least three qualifying plants. The plant totals cover only issuers with a qualifying change measure. [Full CSV](../../outputs/s3_m3_coverage.csv)

| Formation | Scenario | Issuers | Plants |
| --- | --- | --- | --- |
| 2011 | relaxed | 0 | 0 |
| 2011 | strict | 0 | 0 |
| 2012 | relaxed | 0 | 0 |
| 2012 | strict | 0 | 0 |
| 2013 | relaxed | 0 | 0 |
| 2013 | strict | 0 | 0 |
| 2014 | relaxed | 0 | 0 |
| 2014 | strict | 0 | 0 |
| 2015 | relaxed | 0 | 0 |
| 2015 | strict | 0 | 0 |
| 2016 | relaxed | 267 | 2821 |
| 2016 | strict | 0 | 0 |
| 2017 | relaxed | 266 | 2788 |
| 2017 | strict | 0 | 0 |
| 2018 | relaxed | 253 | 2754 |
| 2018 | strict | 0 | 0 |
| 2019 | relaxed | 254 | 2855 |
| 2019 | strict | 0 | 0 |
| 2020 | relaxed | 254 | 2938 |
| 2020 | strict | 243 | 2578 |
| 2021 | relaxed | 256 | 2919 |
| 2021 | strict | 243 | 2621 |
| 2022 | relaxed | 256 | 2910 |
| 2022 | strict | 244 | 2660 |
| 2023 | relaxed | 251 | 2826 |
| 2023 | strict | 236 | 2606 |
| 2024 | relaxed | 247 | 2814 |
| 2024 | strict | 235 | 2602 |
| 2025 | relaxed | 246 | 2811 |
| 2025 | strict | 238 | 2641 |

### First formation with at least 100 issuers

[Full CSV](../../outputs/s3_m3_first_100.csv)

| Scenario | Formation |
| --- | --- |
| relaxed | 2016 |
| strict | 2020 |

## S4. Persistence and dispersion

### M2 within-group dispersion

Each statistic summarizes the sample standard deviation of log intensity across used groups. [Full CSV](../../outputs/s4_m2_dispersion.csv)

| Formation | Grouping | Groups | Median | Minimum | Maximum |
| --- | --- | --- | --- | --- | --- |
| 2011 | division_merge | 11 | 2.61553167 | 1.16803507 | 3.82329755 |
| 2011 | primary | 9 | 2.61553167 | 1.16803507 | 3.82329755 |
| 2012 | division_merge | 13 | 3.02968434 | 1.83998933 | 4.2612692 |
| 2012 | primary | 10 | 2.9300488 | 1.83998933 | 3.7808674 |
| 2013 | division_merge | 13 | 2.98993546 | 1.89906906 | 5.03431815 |
| 2013 | primary | 10 | 2.82149672 | 1.89906906 | 3.7100255 |
| 2014 | division_merge | 14 | 3.08303479 | 2.02654217 | 5.01179453 |
| 2014 | primary | 12 | 3.05488667 | 2.02654217 | 4.21236959 |
| 2015 | division_merge | 13 | 3.17930445 | 1.81015275 | 4.93759995 |
| 2015 | primary | 11 | 3.16923866 | 1.81015275 | 4.20163354 |
| 2016 | division_merge | 14 | 3.26411086 | 2.05147297 | 4.72870747 |
| 2016 | primary | 12 | 3.208958 | 2.05147297 | 4.47647801 |
| 2017 | division_merge | 13 | 3.36455976 | 2.57922487 | 5.10291503 |
| 2017 | primary | 11 | 3.35819778 | 2.57922487 | 4.09997806 |
| 2018 | division_merge | 12 | 3.4807948 | 2.72185805 | 4.32350823 |
| 2018 | primary | 11 | 3.46052874 | 2.72185805 | 4.32350823 |
| 2019 | division_merge | 15 | 3.42063451 | 2.20721408 | 4.98861095 |
| 2019 | primary | 13 | 3.36483136 | 2.20721408 | 4.02754455 |
| 2020 | division_merge | 15 | 3.72790412 | 2.37655566 | 4.40716238 |
| 2020 | primary | 13 | 3.588717 | 2.37655566 | 4.40716238 |
| 2021 | division_merge | 15 | 3.65273485 | 2.58778464 | 4.19240178 |
| 2021 | primary | 13 | 3.65273485 | 2.58778464 | 4.19240178 |
| 2022 | division_merge | 15 | 3.61636214 | 2.66296741 | 8.96138053 |
| 2022 | primary | 13 | 3.61636214 | 2.66296741 | 8.96138053 |
| 2023 | division_merge | 14 | 3.81355458 | 2.71203768 | 4.39854734 |
| 2023 | primary | 12 | 3.74443435 | 2.71203768 | 4.39854734 |
| 2024 | division_merge | 14 | 3.59885946 | 2.17522599 | 4.23695309 |
| 2024 | primary | 12 | 3.49158326 | 2.17522599 | 4.23024008 |
| 2025 | division_merge | 14 | 3.48603213 | 2.62594879 | 4.38525353 |
| 2025 | primary | 12 | 3.41643118 | 2.62594879 | 4.38525353 |

### M2 membership transition matrices

Each cell lists five counts ordered by current membership H1, H2, T1, T2, T3. H means half and T means tercile. Column headers give the prior membership. The population is issuers present in used groups at both formations. [Full CSV](../../outputs/s4_m2_transitions.csv)

| Prior | Current | Grouping | From H1 | From H2 | From T1 | From T2 | From T3 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2011 | 2012 | division_merge | 0, 0, 5, 0, 1 | 0, 0, 1, 4, 0 | 0, 0, 70, 10, 1 | 0, 0, 18, 59, 4 | 0, 0, 2, 12, 62 |
| 2011 | 2012 | primary | 0, 0, 5, 0, 1 | 0, 0, 1, 4, 0 | 0, 0, 58, 8, 1 | 0, 0, 14, 51, 4 | 0, 0, 1, 8, 55 |
| 2012 | 2013 | division_merge | 0, 0, 0, 0, 0 | 0, 0, 0, 0, 0 | 0, 0, 105, 17, 2 | 0, 0, 16, 90, 15 | 0, 0, 2, 15, 98 |
| 2012 | 2013 | primary | 0, 0, 0, 0, 0 | 0, 0, 0, 0, 0 | 0, 0, 88, 13, 1 | 0, 0, 13, 75, 12 | 0, 0, 1, 14, 80 |
| 2013 | 2014 | division_merge | 0, 0, 0, 0, 0 | 0, 0, 0, 0, 0 | 11, 1, 93, 15, 3 | 2, 6, 15, 82, 16 | 0, 7, 0, 14, 86 |
| 2013 | 2014 | primary | 0, 0, 0, 0, 0 | 0, 0, 0, 0, 0 | 5, 0, 84, 13, 2 | 1, 3, 9, 75, 14 | 0, 2, 0, 11, 78 |
| 2014 | 2015 | division_merge | 5, 0, 6, 3, 0 | 0, 5, 0, 4, 6 | 0, 0, 96, 17, 1 | 0, 0, 14, 86, 11 | 0, 0, 0, 8, 96 |
| 2014 | 2015 | primary | 5, 0, 3, 2, 0 | 0, 5, 0, 2, 3 | 0, 0, 84, 15, 1 | 0, 0, 11, 76, 10 | 0, 0, 0, 7, 86 |
| 2015 | 2016 | division_merge | 3, 0, 0, 0, 0 | 0, 4, 0, 0, 0 | 3, 0, 100, 15, 1 | 1, 2, 15, 85, 13 | 0, 3, 1, 12, 94 |
| 2015 | 2016 | primary | 3, 0, 0, 0, 0 | 0, 4, 0, 0, 0 | 0, 0, 89, 14, 1 | 0, 0, 13, 75, 12 | 0, 0, 1, 10, 84 |
| 2016 | 2017 | division_merge | 5, 0, 0, 4, 1 | 0, 5, 0, 0, 4 | 0, 0, 98, 14, 3 | 0, 0, 15, 85, 13 | 0, 0, 1, 14, 90 |
| 2016 | 2017 | primary | 5, 0, 0, 0, 0 | 0, 5, 0, 0, 0 | 0, 0, 85, 12, 3 | 0, 0, 13, 78, 12 | 0, 0, 1, 10, 81 |
| 2017 | 2018 | division_merge | 4, 0, 0, 0, 0 | 1, 4, 0, 0, 0 | 0, 0, 98, 14, 1 | 0, 0, 14, 90, 6 | 0, 0, 1, 11, 97 |
| 2017 | 2018 | primary | 4, 0, 0, 0, 0 | 1, 4, 0, 0, 0 | 0, 0, 90, 13, 1 | 0, 0, 11, 80, 6 | 0, 0, 1, 9, 86 |
| 2018 | 2019 | division_merge | 0, 0, 4, 1, 0 | 0, 0, 0, 2, 3 | 0, 0, 95, 21, 0 | 0, 0, 13, 84, 17 | 0, 0, 2, 9, 95 |
| 2018 | 2019 | primary | 0, 0, 4, 1, 0 | 0, 0, 0, 2, 3 | 0, 0, 84, 19, 0 | 0, 0, 9, 78, 14 | 0, 0, 2, 7, 86 |
| 2019 | 2020 | division_merge | 0, 0, 0, 0, 0 | 0, 0, 0, 0, 0 | 0, 0, 124, 21, 1 | 0, 0, 16, 120, 9 | 0, 0, 2, 10, 132 |
| 2019 | 2020 | primary | 0, 0, 0, 0, 0 | 0, 0, 0, 0, 0 | 0, 0, 112, 20, 1 | 0, 0, 15, 108, 9 | 0, 0, 2, 9, 119 |
| 2020 | 2021 | division_merge | 0, 0, 0, 0, 0 | 0, 0, 0, 0, 0 | 0, 0, 124, 17, 1 | 0, 0, 17, 117, 12 | 0, 0, 1, 11, 127 |
| 2020 | 2021 | primary | 0, 0, 0, 0, 0 | 0, 0, 0, 0, 0 | 0, 0, 112, 14, 1 | 0, 0, 15, 107, 10 | 0, 0, 1, 11, 116 |
| 2021 | 2022 | division_merge | 0, 0, 0, 0, 0 | 0, 0, 0, 0, 0 | 3, 0, 124, 11, 3 | 2, 1, 12, 117, 12 | 0, 4, 1, 11, 122 |
| 2021 | 2022 | primary | 0, 0, 0, 0, 0 | 0, 0, 0, 0, 0 | 3, 0, 111, 11, 3 | 2, 1, 11, 105, 11 | 0, 4, 0, 11, 110 |
| 2022 | 2023 | division_merge | 0, 0, 4, 0, 0 | 0, 0, 0, 2, 3 | 4, 0, 120, 14, 2 | 2, 1, 9, 109, 14 | 0, 4, 2, 14, 118 |
| 2022 | 2023 | primary | 0, 0, 0, 0, 0 | 0, 0, 0, 0, 0 | 4, 0, 109, 13, 2 | 2, 1, 9, 99, 11 | 0, 4, 2, 11, 108 |
| 2023 | 2024 | division_merge | 5, 1, 0, 0, 0 | 1, 4, 0, 0, 0 | 3, 0, 119, 12, 3 | 3, 1, 16, 102, 16 | 0, 4, 1, 18, 114 |
| 2023 | 2024 | primary | 5, 1, 0, 0, 0 | 1, 4, 0, 0, 0 | 3, 0, 103, 10, 3 | 3, 1, 15, 90, 13 | 0, 4, 1, 16, 101 |
| 2024 | 2025 | division_merge | 11, 0, 0, 0, 0 | 0, 10, 0, 0, 0 | 0, 0, 120, 14, 2 | 0, 0, 11, 110, 15 | 0, 0, 2, 12, 116 |
| 2024 | 2025 | primary | 11, 0, 0, 0, 0 | 0, 10, 0, 0, 0 | 0, 0, 105, 11, 2 | 0, 0, 10, 96, 14 | 0, 0, 2, 11, 101 |

### M2 same-tercile share

The denominator includes issuers assigned to terciles at both dates. [Full CSV](../../outputs/s4_m2_persistence.csv)

| Prior | Formation | Grouping | In both | In terciles at both | Same tercile | Share |
| --- | --- | --- | --- | --- | --- | --- |
| 2011 | 2012 | division_merge | 249 | 238 | 191 | 80.25% |
| 2011 | 2012 | primary | 211 | 200 | 164 | 82.00% |
| 2012 | 2013 | division_merge | 360 | 360 | 293 | 81.39% |
| 2012 | 2013 | primary | 297 | 297 | 243 | 81.82% |
| 2013 | 2014 | division_merge | 351 | 324 | 261 | 80.56% |
| 2013 | 2014 | primary | 297 | 286 | 237 | 82.87% |
| 2014 | 2015 | division_merge | 358 | 329 | 278 | 84.50% |
| 2014 | 2015 | primary | 310 | 290 | 246 | 84.83% |
| 2015 | 2016 | division_merge | 352 | 336 | 279 | 83.04% |
| 2015 | 2016 | primary | 306 | 299 | 248 | 82.94% |
| 2016 | 2017 | division_merge | 352 | 333 | 273 | 81.98% |
| 2016 | 2017 | primary | 305 | 295 | 244 | 82.71% |
| 2017 | 2018 | division_merge | 341 | 332 | 285 | 85.84% |
| 2017 | 2018 | primary | 306 | 297 | 256 | 86.20% |
| 2018 | 2019 | division_merge | 346 | 336 | 274 | 81.55% |
| 2018 | 2019 | primary | 309 | 299 | 248 | 82.94% |
| 2019 | 2020 | division_merge | 435 | 435 | 376 | 86.44% |
| 2019 | 2020 | primary | 395 | 395 | 339 | 85.82% |
| 2020 | 2021 | division_merge | 427 | 427 | 368 | 86.18% |
| 2020 | 2021 | primary | 387 | 387 | 335 | 86.56% |
| 2021 | 2022 | division_merge | 423 | 413 | 363 | 87.89% |
| 2021 | 2022 | primary | 383 | 373 | 326 | 87.40% |
| 2022 | 2023 | division_merge | 422 | 402 | 347 | 86.32% |
| 2022 | 2023 | primary | 375 | 364 | 316 | 86.81% |
| 2023 | 2024 | division_merge | 423 | 401 | 335 | 83.54% |
| 2023 | 2024 | primary | 374 | 352 | 294 | 83.52% |
| 2024 | 2025 | division_merge | 423 | 402 | 346 | 86.07% |
| 2024 | 2025 | primary | 373 | 352 | 302 | 85.80% |

### M2 used groups entering and leaving

A group is tracked by its two-digit SIC code or merged division key. [Full CSV](../../outputs/s4_m2_group_turnover.csv)

| Prior | Formation | Grouping | Entered | Left |
| --- | --- | --- | --- | --- |
| 2011 | 2012 | division_merge | 2 | 0 |
| 2011 | 2012 | primary | 1 | 0 |
| 2012 | 2013 | division_merge | 0 | 0 |
| 2012 | 2013 | primary | 0 | 0 |
| 2013 | 2014 | division_merge | 2 | 1 |
| 2013 | 2014 | primary | 2 | 0 |
| 2014 | 2015 | division_merge | 0 | 1 |
| 2014 | 2015 | primary | 0 | 1 |
| 2015 | 2016 | division_merge | 1 | 0 |
| 2015 | 2016 | primary | 1 | 0 |
| 2016 | 2017 | division_merge | 0 | 1 |
| 2016 | 2017 | primary | 0 | 1 |
| 2017 | 2018 | division_merge | 0 | 1 |
| 2017 | 2018 | primary | 0 | 0 |
| 2018 | 2019 | division_merge | 3 | 0 |
| 2018 | 2019 | primary | 2 | 0 |
| 2019 | 2020 | division_merge | 0 | 0 |
| 2019 | 2020 | primary | 0 | 0 |
| 2020 | 2021 | division_merge | 0 | 0 |
| 2020 | 2021 | primary | 0 | 0 |
| 2021 | 2022 | division_merge | 0 | 0 |
| 2021 | 2022 | primary | 0 | 0 |
| 2022 | 2023 | division_merge | 0 | 1 |
| 2022 | 2023 | primary | 0 | 1 |
| 2023 | 2024 | division_merge | 0 | 0 |
| 2023 | 2024 | primary | 0 | 0 |
| 2024 | 2025 | division_merge | 0 | 0 |
| 2024 | 2025 | primary | 0 | 0 |

### M3 persistence of change direction

The denominator is issuers present at both formations. Zero is a separate sign. [Full CSV](../../outputs/s4_m3_sign_persistence.csv)

| Prior | Formation | Scenario | In both | Same sign | Share |
| --- | --- | --- | --- | --- | --- |
| 2011 | 2012 | relaxed | 0 | 0 | Undefined |
| 2011 | 2012 | strict | 0 | 0 | Undefined |
| 2012 | 2013 | relaxed | 0 | 0 | Undefined |
| 2012 | 2013 | strict | 0 | 0 | Undefined |
| 2013 | 2014 | relaxed | 0 | 0 | Undefined |
| 2013 | 2014 | strict | 0 | 0 | Undefined |
| 2014 | 2015 | relaxed | 0 | 0 | Undefined |
| 2014 | 2015 | strict | 0 | 0 | Undefined |
| 2015 | 2016 | relaxed | 0 | 0 | Undefined |
| 2015 | 2016 | strict | 0 | 0 | Undefined |
| 2016 | 2017 | relaxed | 251 | 209 | 83.27% |
| 2016 | 2017 | strict | 0 | 0 | Undefined |
| 2017 | 2018 | relaxed | 246 | 186 | 75.61% |
| 2017 | 2018 | strict | 0 | 0 | Undefined |
| 2018 | 2019 | relaxed | 238 | 198 | 83.19% |
| 2018 | 2019 | strict | 0 | 0 | Undefined |
| 2019 | 2020 | relaxed | 237 | 183 | 77.22% |
| 2019 | 2020 | strict | 0 | 0 | Undefined |
| 2020 | 2021 | relaxed | 238 | 179 | 75.21% |
| 2020 | 2021 | strict | 228 | 169 | 74.12% |
| 2021 | 2022 | relaxed | 244 | 182 | 74.59% |
| 2021 | 2022 | strict | 232 | 178 | 76.72% |
| 2022 | 2023 | relaxed | 241 | 177 | 73.44% |
| 2022 | 2023 | strict | 228 | 170 | 74.56% |
| 2023 | 2024 | relaxed | 235 | 189 | 80.43% |
| 2023 | 2024 | strict | 223 | 182 | 81.61% |
| 2024 | 2025 | relaxed | 234 | 180 | 76.92% |
| 2024 | 2025 | strict | 222 | 172 | 77.48% |

## S5. Screening population

### Population accounting and flags

The comparison set consists of issuers in used groups. The outside share uses all eligible issuers as its denominator. Different filing compares the selected revenue accession with the most recent qualifying annual revenue-fact accession available before formation for that issuer and fiscal-end year. Coverage of filings without a qualifying fact in the cache is NOT VERIFIED. [Full CSV](../../outputs/s5_screen_population.csv)

| Formation | Grouping | Eligible | Comparison | Highest bucket | Retained | Outside | Outside share | Type 1A fill | Ambiguous links held out | Different filing | Filing comparison unverified |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2011 | division_merge | 277 | 262 | 84 | 178 | 15 | 5.42% | 0 | 0 | 0 | 0 |
| 2011 | primary | 277 | 222 | 72 | 150 | 55 | 19.86% | 0 | 0 | 0 | 0 |
| 2012 | division_merge | 397 | 380 | 121 | 259 | 17 | 4.28% | 0 | 0 | 1 | 0 |
| 2012 | primary | 397 | 313 | 100 | 213 | 84 | 21.16% | 0 | 0 | 1 | 0 |
| 2013 | division_merge | 400 | 385 | 124 | 261 | 15 | 3.75% | 0 | 0 | 0 | 0 |
| 2013 | primary | 400 | 318 | 102 | 216 | 82 | 20.50% | 0 | 0 | 0 | 0 |
| 2014 | division_merge | 413 | 390 | 130 | 260 | 23 | 5.57% | 0 | 0 | 0 | 0 |
| 2014 | primary | 413 | 342 | 115 | 227 | 71 | 17.19% | 0 | 0 | 0 | 0 |
| 2015 | division_merge | 408 | 385 | 125 | 260 | 23 | 5.64% | 0 | 0 | 0 | 0 |
| 2015 | primary | 408 | 332 | 108 | 224 | 76 | 18.63% | 0 | 0 | 0 | 0 |
| 2016 | division_merge | 409 | 385 | 126 | 259 | 24 | 5.87% | 0 | 0 | 0 | 0 |
| 2016 | primary | 409 | 340 | 112 | 228 | 69 | 16.87% | 0 | 0 | 0 | 0 |
| 2017 | division_merge | 403 | 375 | 123 | 252 | 28 | 6.95% | 0 | 0 | 1 | 0 |
| 2017 | primary | 403 | 323 | 106 | 217 | 80 | 19.85% | 0 | 0 | 1 | 0 |
| 2018 | division_merge | 398 | 365 | 120 | 245 | 33 | 8.29% | 0 | 0 | 0 | 0 |
| 2018 | primary | 398 | 327 | 108 | 219 | 71 | 17.84% | 0 | 0 | 0 | 0 |
| 2019 | division_merge | 484 | 458 | 148 | 310 | 26 | 5.37% | 0 | 2 | 0 | 0 |
| 2019 | primary | 484 | 415 | 134 | 281 | 69 | 14.26% | 0 | 2 | 0 | 0 |
| 2020 | division_merge | 483 | 459 | 146 | 313 | 24 | 4.97% | 0 | 4 | 0 | 0 |
| 2020 | primary | 483 | 415 | 132 | 283 | 68 | 14.08% | 0 | 4 | 0 | 0 |
| 2021 | division_merge | 473 | 445 | 144 | 301 | 28 | 5.92% | 0 | 4 | 0 | 0 |
| 2021 | primary | 473 | 404 | 131 | 273 | 69 | 14.59% | 0 | 4 | 0 | 0 |
| 2022 | division_merge | 481 | 449 | 147 | 302 | 32 | 6.65% | 257 | 4 | 0 | 0 |
| 2022 | primary | 481 | 407 | 134 | 273 | 74 | 15.38% | 236 | 4 | 0 | 0 |
| 2023 | division_merge | 473 | 443 | 146 | 297 | 30 | 6.34% | 274 | 3 | 1 | 0 |
| 2023 | primary | 473 | 392 | 130 | 262 | 81 | 17.12% | 245 | 3 | 1 | 0 |
| 2024 | division_merge | 468 | 438 | 144 | 294 | 30 | 6.41% | 83 | 3 | 0 | 0 |
| 2024 | primary | 468 | 386 | 127 | 259 | 82 | 17.52% | 74 | 3 | 0 | 0 |
| 2025 | division_merge | 464 | 434 | 143 | 291 | 30 | 6.47% | 237 | 3 | 0 | 0 |
| 2025 | primary | 464 | 382 | 127 | 255 | 82 | 17.67% | 209 | 3 | 0 | 0 |

## S6. Enforcement

### Cases within M2 comparison sets

Each event definition cell is issuers with at least one eligible case in the prior three years / issuers with none. The ECHO and FRS snapshot is November 25, 2026. Historical case entry timing is NOT VERIFIED. [Full CSV](../../outputs/s6_enforcement_comparison.csv)

| Formation | Grouping | Lag (days) | Comparison | Settlement entered | Settlement lodged | Complaint filed |
| --- | --- | --- | --- | --- | --- | --- |
| 2011 | division_merge | 0 | 262 | 54 / 208 | 9 / 253 | 37 / 225 |
| 2011 | division_merge | 90 | 262 | 44 / 218 | 7 / 255 | 31 / 231 |
| 2011 | primary | 0 | 222 | 46 / 176 | 7 / 215 | 30 / 192 |
| 2011 | primary | 90 | 222 | 40 / 182 | 5 / 217 | 27 / 195 |
| 2012 | division_merge | 0 | 380 | 114 / 266 | 18 / 362 | 84 / 296 |
| 2012 | division_merge | 90 | 380 | 110 / 270 | 15 / 365 | 82 / 298 |
| 2012 | primary | 0 | 313 | 96 / 217 | 14 / 299 | 70 / 243 |
| 2012 | primary | 90 | 313 | 93 / 220 | 11 / 302 | 69 / 244 |
| 2013 | division_merge | 0 | 385 | 133 / 252 | 30 / 355 | 107 / 278 |
| 2013 | division_merge | 90 | 385 | 129 / 256 | 26 / 359 | 101 / 284 |
| 2013 | primary | 0 | 318 | 112 / 206 | 26 / 292 | 91 / 227 |
| 2013 | primary | 90 | 318 | 109 / 209 | 22 / 296 | 85 / 233 |
| 2014 | division_merge | 0 | 390 | 133 / 257 | 27 / 363 | 105 / 285 |
| 2014 | division_merge | 90 | 390 | 128 / 262 | 27 / 363 | 101 / 289 |
| 2014 | primary | 0 | 342 | 121 / 221 | 26 / 316 | 96 / 246 |
| 2014 | primary | 90 | 342 | 116 / 226 | 26 / 316 | 92 / 250 |
| 2015 | division_merge | 0 | 385 | 116 / 269 | 28 / 357 | 97 / 288 |
| 2015 | division_merge | 90 | 385 | 109 / 276 | 27 / 358 | 91 / 294 |
| 2015 | primary | 0 | 332 | 104 / 228 | 24 / 308 | 87 / 245 |
| 2015 | primary | 90 | 332 | 98 / 234 | 23 / 309 | 82 / 250 |
| 2016 | division_merge | 0 | 385 | 109 / 276 | 21 / 364 | 93 / 292 |
| 2016 | division_merge | 90 | 385 | 105 / 280 | 21 / 364 | 90 / 295 |
| 2016 | primary | 0 | 340 | 98 / 242 | 16 / 324 | 82 / 258 |
| 2016 | primary | 90 | 340 | 95 / 245 | 16 / 324 | 79 / 261 |
| 2017 | division_merge | 0 | 375 | 86 / 289 | 17 / 358 | 73 / 302 |
| 2017 | division_merge | 90 | 375 | 86 / 289 | 16 / 359 | 73 / 302 |
| 2017 | primary | 0 | 323 | 73 / 250 | 10 / 313 | 61 / 262 |
| 2017 | primary | 90 | 323 | 73 / 250 | 10 / 313 | 61 / 262 |
| 2018 | division_merge | 0 | 365 | 70 / 295 | 9 / 356 | 60 / 305 |
| 2018 | division_merge | 90 | 365 | 69 / 296 | 9 / 356 | 59 / 306 |
| 2018 | primary | 0 | 327 | 62 / 265 | 7 / 320 | 53 / 274 |
| 2018 | primary | 90 | 327 | 61 / 266 | 7 / 320 | 52 / 275 |
| 2019 | division_merge | 0 | 458 | 89 / 369 | 14 / 444 | 79 / 379 |
| 2019 | division_merge | 90 | 458 | 82 / 376 | 14 / 444 | 74 / 384 |
| 2019 | primary | 0 | 415 | 82 / 333 | 12 / 403 | 72 / 343 |
| 2019 | primary | 90 | 415 | 76 / 339 | 12 / 403 | 68 / 347 |
| 2020 | division_merge | 0 | 459 | 93 / 366 | 20 / 439 | 85 / 374 |
| 2020 | division_merge | 90 | 459 | 90 / 369 | 16 / 443 | 82 / 377 |
| 2020 | primary | 0 | 415 | 85 / 330 | 19 / 396 | 78 / 337 |
| 2020 | primary | 90 | 415 | 82 / 333 | 15 / 400 | 75 / 340 |
| 2021 | division_merge | 0 | 445 | 97 / 348 | 19 / 426 | 83 / 362 |
| 2021 | division_merge | 90 | 445 | 95 / 350 | 18 / 427 | 81 / 364 |
| 2021 | primary | 0 | 404 | 90 / 314 | 19 / 385 | 77 / 327 |
| 2021 | primary | 90 | 404 | 88 / 316 | 18 / 386 | 75 / 329 |
| 2022 | division_merge | 0 | 449 | 105 / 344 | 18 / 431 | 91 / 358 |
| 2022 | division_merge | 90 | 449 | 101 / 348 | 18 / 431 | 88 / 361 |
| 2022 | primary | 0 | 407 | 101 / 306 | 17 / 390 | 88 / 319 |
| 2022 | primary | 90 | 407 | 97 / 310 | 17 / 390 | 85 / 322 |
| 2023 | division_merge | 0 | 443 | 102 / 341 | 9 / 434 | 84 / 359 |
| 2023 | division_merge | 90 | 443 | 96 / 347 | 7 / 436 | 81 / 362 |
| 2023 | primary | 0 | 392 | 94 / 298 | 8 / 384 | 78 / 314 |
| 2023 | primary | 90 | 392 | 88 / 304 | 6 / 386 | 75 / 317 |
| 2024 | division_merge | 0 | 438 | 114 / 324 | 10 / 428 | 93 / 345 |
| 2024 | division_merge | 90 | 438 | 109 / 329 | 8 / 430 | 88 / 350 |
| 2024 | primary | 0 | 386 | 103 / 283 | 9 / 377 | 84 / 302 |
| 2024 | primary | 90 | 386 | 98 / 288 | 7 / 379 | 79 / 307 |
| 2025 | division_merge | 0 | 434 | 106 / 328 | 7 / 427 | 90 / 344 |
| 2025 | division_merge | 90 | 434 | 102 / 332 | 7 / 427 | 88 / 346 |
| 2025 | primary | 0 | 382 | 94 / 288 | 7 / 375 | 80 / 302 |
| 2025 | primary | 90 | 382 | 90 / 292 | 7 / 375 | 78 / 304 |

## S7. Tests

### make test

```text
Ran 32 tests in 2.374s
OK (skipped=11)
```

### Cached build and replays

```text
Ran 32 tests in 1.811s
OK
```

## Run note

Completed S1 through S8 on November 26, 2026, Pacific time. The run took approximately 12 minutes. The two active rebuilds took about 6 minutes 16 seconds and 6 minutes 19 seconds. Credit usage is NOT VERIFIED because the workspace exposes no credit meter. The run made zero SEC requests.

All 32 tests passed with the cached build and both replays enabled. The active rebuilds matched on the 28 CSV SHA-256 hashes and the metadata sidecar after the sidecars were finalized from the persistent-table inventories. The schemas, comments and ordered-content SHA-256 hashes matched for all 64 DuckDB tables. The database files had different byte-level hashes.

The three active signal CSVs match the F6 versions byte for byte. The USD-only default changes panel fields and reduces M2 eligibility from 474 to 473 for the 2023 formation. The affected issuer-year was outside the primary used groups. All 16 previous generated files, including the metadata sidecar, match the F6 commit under the pre-review replay.

### Scenario hashes

Each full CSV carries the scenario's SHA-256. The coverage subtotal uses the base build digest.

| Report | Scenario | SHA-256 |
| --- | --- | --- |
| s1_currency_coverage |  | `a0fee7cd4548992263becd3620c19a1407aca5620a9181368d462c317f8182fd` |
| s1_currency_eligibility | usd_only=false | `e5c98a68c506fc647345ab7c176f657b3da025d967e0ce252bd97bcd6567a847` |
| s1_currency_eligibility | usd_only=true | `9183c34c2f7afe596282aeb56e919e512c33914ebe32b7b9f1d511fd924f902b` |
| s2_grouping_summary | grouping=division_merge | `4b7b8d9dbf7bdf1f1d246f887e3cc22a334bb538e3c4b6e58e64971a434389c8` |
| s2_grouping_summary | grouping=primary | `9183c34c2f7afe596282aeb56e919e512c33914ebe32b7b9f1d511fd924f902b` |
| s3_m3_coverage | m3_scenario=relaxed | `2ca410be893c393b4de992b2addf53e82999a85c6f74295ecfbe6a2e3363d59f` |
| s3_m3_coverage | m3_scenario=strict | `cdf7a513bd355c4f697f2aab2b2a7b2186465970adfbe149166474f3618551f0` |
| s6_enforcement_comparison | grouping=division_merge, m4_entry_lag_days=0 | `c9eae9baf82c8abb4c6d6334f5da083a82215eeb1cdc830f06cf70bcb974bb5f` |
| s6_enforcement_comparison | grouping=division_merge, m4_entry_lag_days=90 | `c6a31a2d5eca8c5e539e9086a24cc4062ff2c36749c1a2f4e71393af428e1158` |
| s6_enforcement_comparison | grouping=primary, m4_entry_lag_days=0 | `3d31f38e55c4139025cd5e9c39c9c4e39c65da6907c76c8badb74d84d8e4b3d6` |
| s6_enforcement_comparison | grouping=primary, m4_entry_lag_days=90 | `d29ae8efeb4047487b7a525b1b3631aa902a2670e5eead04f80d692b13db814e` |
