# Company Facts gaps

The bulk ZIP lacks 600 pool CIKs. Fourteen have active issuer-years, covering 17 issuer-years. There were no active current-pool CIKs in the gap. I requested the 14 active gaps in descending issuer-year count with CIK as a tie-break. Every request returned HTTP 404, so their Company Facts availability is NOT VERIFIED and no revenue observations were added. The other 586 gaps have no active issuer-year and were outside the targeted fetch. [Gap inventory](../../outputs/companyfacts_gaps.csv) · [Request log](../../outputs/companyfacts_requests.csv)

In the active panel, 17 issuer-years lack revenue because the CIK is missing from the cache and 878 lack revenue because no qualifying fact appears in the cached CIK member. This is fiscal-year coverage, independent of the formation cutoff. [Issuer-year evidence](../../outputs/companyfacts_issuer_year_coverage.csv)
