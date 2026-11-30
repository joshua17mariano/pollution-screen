# Company Facts gaps

The bulk ZIP lacks 600 pool CIKs. Fourteen have active issuer-years, covering 17 issuer-years. There were no active current-pool CIKs in the gap. The prior requests for all 14 active gaps returned HTTP 404. The build reads the existing request log and marks those CIKs in `sec_revenue_cache_gaps` as `no Company Facts at the SEC (HTTP 404)`. The other 586 cache gaps retain `NOT VERIFIED` status. The rebuild made zero SEC requests and added zero revenue observations for these CIKs. [Gap inventory](../../outputs/companyfacts_gaps.csv) · [Request log](../../outputs/companyfacts_requests.csv)

In the active panel, 17 issuer-years lack revenue because the CIK is missing from the cache and 878 lack revenue because no qualifying fact appears in the cached CIK member. This is fiscal-year coverage, independent of the formation cutoff. [Issuer-year evidence](../../outputs/companyfacts_issuer_year_coverage.csv)
