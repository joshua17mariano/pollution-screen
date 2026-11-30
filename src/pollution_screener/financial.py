"""Cached annual XBRL observations and point-in-time financial inputs."""

from datetime import date
from math import isfinite


OPERATING_FALLBACK_TAGS = {
    "pretax_income": (
        "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
        "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments",
    ),
    "interest_expense": ("InterestExpense",),
    "costs_expenses": ("CostsAndExpenses",),
}
FLOW_TAGS = {
    **OPERATING_FALLBACK_TAGS,
    "operating_income": ("OperatingIncomeLoss",),
    "net_income": ("NetIncomeLoss", "ProfitLoss"),
    "operating_cash": ("NetCashProvidedByUsedInOperatingActivities",
                       "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"),
    "diluted_shares": ("WeightedAverageNumberOfDilutedSharesOutstanding",),
}
INSTANT_TAGS = {
    "assets": ("Assets",),
    "liabilities": ("Liabilities",),
    "current_liabilities": ("LiabilitiesCurrent",),
    "noncurrent_liabilities": ("LiabilitiesNoncurrent",),
    "equity": ("StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"),
    "current_assets": ("AssetsCurrent",),
    "retained_earnings": ("RetainedEarningsAccumulatedDeficit",),
    "cover_shares": ("EntityCommonStockSharesOutstanding",),
}
OBSERVATION_COLUMNS = (
    "cik", "field", "taxonomy", "tag", "tag_priority", "unit", "value", "accession",
    "form", "filed", "period_start", "observation_end",
)
OBSERVATION_TYPES = {
    "tag_priority": "INTEGER", "value": "DOUBLE", "filed": "DATE",
    "period_start": "DATE", "observation_end": "DATE",
}
FINANCIAL_EXPORTS = {
    "b2_tag_coverage": "field,taxonomy,tag,unit",
    "b2_field_coverage": "ry,field",
    "b2_share_coverage": "status",
    "b2_source_manifest": "table_name,source_file",
    "c2_tag_coverage": "field,tag,taxonomy",
}


def financial_tag_index(raw):
    index = {}
    for duration, mapping in ((True, {"revenue": raw["revenue_tags"], **FLOW_TAGS}), (False, INSTANT_TAGS)):
        for field, choices in mapping.items():
            unit = "shares" if field.endswith("_shares") else "USD"
            index.update({tag: (field, unit, duration, priority) for priority, tag in enumerate(choices)})
    return index


def observation_rows(cik, facts, raw, index):
    first, last = raw["first_ry"] - 1, raw["last_ry"]
    forms = set(raw["annual_forms"])
    minimum, maximum = raw["annual_duration_days"]
    rows = set()
    for taxonomy, concepts in facts.items():
        for tag in concepts.keys() & index.keys():
            field, unit, duration, priority = index[tag]
            if field == "cover_shares" and taxonomy != "dei":
                continue
            for fact in concepts[tag]["units"].get(unit, ()):
                start, end, filed = (fact.get(k) for k in ("start", "end", "filed"))
                value, form, accession = (fact.get(k) for k in ("val", "form", "accn"))
                if not (end and filed and accession and form in forms and isinstance(value, (int, float))
                        and isfinite(value) and bool(start) == duration):
                    continue
                # A cover-page share count can be measured after the financial period closed.
                if not first <= int(end[:4]) <= last + (field == "cover_shares") or end > filed:
                    continue
                if duration and not minimum <= (date.fromisoformat(end) - date.fromisoformat(start)).days <= maximum:
                    continue
                rows.add((cik, field, taxonomy, tag, priority, unit, value, accession, form, filed, start or "", end))
    return sorted(rows)


def build_financial_inputs(db):
    db.execute("""
        CREATE TABLE financial_share_cover_status AS
        WITH matched AS (
            SELECT o.cik,o.accession,o.filed,o.form,f.report_date,o.observation_end,
                   o.taxonomy,o.tag,o.tag_priority,o.unit,o.value
            FROM financial_observations o LEFT JOIN sec_annual_filings f USING(cik,accession,form,filed)
            WHERE o.field='cover_shares'
            QUALIFY dense_rank() OVER (PARTITION BY o.cik,o.accession ORDER BY o.observation_end DESC)=1
        )
        SELECT cik,accession,filed,form,report_date,observation_end,taxonomy,tag,tag_priority,unit,
               CASE WHEN report_date IS NULL THEN 'report period NOT VERIFIED'
                    WHEN count(DISTINCT value)>1 THEN 'share class breakdown NOT VERIFIED'
                    ELSE 'usable entity-wide cover fact' END AS status,
               CASE WHEN count(DISTINCT value)=1 THEN min(value) END AS value
        FROM matched
        GROUP BY cik,accession,filed,form,report_date,observation_end,taxonomy,tag,tag_priority,unit;

        CREATE TABLE financial_candidates AS
        WITH annual_periods AS (
            SELECT cik,observation_end AS period_end FROM financial_observations
            WHERE period_start IS NOT NULL AND field NOT IN ('pretax_income','interest_expense','costs_expenses')
            UNION SELECT cik,report_date FROM sec_annual_filings WHERE report_date IS NOT NULL
        ), base AS (
            SELECT o.cik,CASE WHEN o.field='diluted_shares' THEN 'shares' ELSE o.field END AS field,
                   o.taxonomy,o.tag,o.tag_priority,o.unit,o.value,o.accession,o.form,o.filed,
                   o.period_start,o.observation_end AS period_end,o.observation_end,
                   'reported' AS derivation,o.field='diluted_shares' AS fallback_shares
            FROM financial_observations o JOIN annual_periods a
              ON o.cik=a.cik AND o.observation_end=a.period_end
            WHERE o.field<>'cover_shares'
              AND (o.field<>'diluted_shares' OR EXISTS (
                  SELECT 1 FROM sec_annual_filings f WHERE f.cik=o.cik AND f.accession=o.accession
                    AND f.form=o.form AND f.filed=o.filed AND f.report_date=o.observation_end
              ))
            UNION ALL
            SELECT cik,'shares',taxonomy,tag,tag_priority,unit,value,accession,form,filed,
                   NULL::DATE,report_date,observation_end,'reported',false
            FROM financial_share_cover_status WHERE status='usable entity-wide cover fact'
        ), inputs AS (
            SELECT * FROM base
            UNION ALL SELECT * REPLACE ('altman_equity' AS field)
            FROM base WHERE field='equity' AND tag='StockholdersEquity'
            UNION ALL SELECT * REPLACE ('shares_diluted' AS field)
            FROM base WHERE field='shares' AND fallback_shares AND taxonomy='us-gaap'
            UNION ALL SELECT * REPLACE ('shares_cover' AS field)
            FROM base WHERE field='shares' AND NOT fallback_shares
        ), one_per_filing AS (
            SELECT * FROM inputs
            QUALIFY row_number() OVER (PARTITION BY cik,field,accession,period_end
                ORDER BY fallback_shares,tag_priority,(taxonomy='us-gaap') DESC,taxonomy,
                         period_start DESC NULLS LAST,tag,unit,filed DESC,form,observation_end,value)=1
        ), synthesized AS (
            SELECT l.cik,'liabilities' AS field,l.taxonomy,l.tag||'+'||r.tag AS tag,1 AS tag_priority,
                   l.unit,l.value+r.value AS value,l.accession,l.form,l.filed,l.period_start,l.period_end,
                   l.observation_end,'sum_components' AS derivation,false AS fallback_shares
            FROM one_per_filing l JOIN one_per_filing r USING(cik,accession,form,filed,period_end,unit)
            WHERE l.field='current_liabilities' AND r.field='noncurrent_liabilities'
            UNION ALL
            SELECT l.cik,'liabilities',l.taxonomy,l.tag||'-'||r.tag,2,l.unit,l.value-r.value,l.accession,
                   l.form,l.filed,l.period_start,l.period_end,l.observation_end,'assets_minus_equity',false
            FROM one_per_filing l JOIN one_per_filing r USING(cik,accession,form,filed,period_end,unit)
            WHERE l.field='assets' AND r.field='equity'
            UNION ALL
            SELECT l.cik,'operating_income_fallback',l.taxonomy,l.tag||'+'||r.tag,1,l.unit,l.value+r.value,
                   l.accession,l.form,l.filed,l.period_start,l.period_end,l.observation_end,'pretax_plus_interest',false
            FROM one_per_filing l JOIN one_per_filing r USING(cik,accession,form,filed,period_end,unit,period_start)
            WHERE l.field='pretax_income' AND r.field='interest_expense'
            UNION ALL
            SELECT l.cik,'operating_income_fallback',l.taxonomy,l.tag||'-'||r.tag,2,l.unit,l.value-r.value,
                   l.accession,l.form,l.filed,l.period_start,l.period_end,l.observation_end,'revenue_minus_costs',false
            FROM one_per_filing l JOIN one_per_filing r USING(cik,accession,form,filed,period_end,unit,period_start)
            WHERE l.field='revenue' AND r.field='costs_expenses'
        )
        SELECT *,year(period_end)::INTEGER AS fiscal_year FROM (
            SELECT * FROM one_per_filing UNION ALL SELECT * FROM synthesized
        )
        QUALIFY row_number() OVER (PARTITION BY cik,field,accession,period_end
                                   ORDER BY tag_priority,tag)=1;

        CREATE TABLE financial_inputs AS
        WITH eligible AS (
            SELECT cal.ry,cal.formation_date,f.*,
                   max(period_end) FILTER (WHERE field NOT IN ('pretax_income','interest_expense','costs_expenses',
                       'operating_income_fallback','shares_diluted','shares_cover'))
                       OVER (PARTITION BY cal.ry,f.cik,f.fiscal_year) AS fiscal_end
            FROM reporting_calendar cal JOIN financial_candidates f
              ON f.fiscal_year BETWEEN cal.ry-1 AND cal.ry AND f.filed<=cal.formation_date
        )
        SELECT * EXCLUDE(fiscal_end),filed AS availability_date,field='liabilities' AND derivation<>'reported' AS derived_liabilities
        FROM eligible WHERE period_end=fiscal_end
        QUALIFY row_number() OVER (PARTITION BY ry,cik,fiscal_year,field
                                   ORDER BY CASE WHEN field='operating_income_fallback' THEN tag_priority ELSE 0 END,
                                            filed DESC,accession DESC)=1;
    """)


def report_financial_inputs(db, digest):
    db.execute("""
        CREATE TABLE b2_tag_coverage AS
        SELECT field,taxonomy,tag,unit,count(*) AS observations,count(DISTINCT cik) AS issuers,
               ?::VARCHAR AS config_sha256
        FROM financial_observations GROUP BY ALL
    """, [digest])
    db.execute("""
        CREATE TABLE b2_field_coverage AS
        SELECT c.ry,c.formation_date,f.field,count(i.cik) AS issuer_years,
               count(*) FILTER (WHERE i.derived_liabilities) AS derived_liabilities,
               count(*) FILTER (WHERE i.fallback_shares) AS fallback_shares,?::VARCHAR AS config_sha256
        FROM reporting_calendar c CROSS JOIN (SELECT DISTINCT field FROM financial_candidates) f
        LEFT JOIN financial_inputs i ON i.ry=c.ry AND i.fiscal_year=c.ry AND i.field=f.field
        GROUP BY c.ry,c.formation_date,f.field
    """, [digest])
    db.execute("""
        CREATE TABLE b2_share_coverage AS
        SELECT status,count(*) AS filing_count,?::VARCHAR AS config_sha256
        FROM financial_share_cover_status GROUP BY status
    """, [digest])


def report_operating_tags(db):
    db.execute("CREATE TEMP TABLE operating_tag_candidates(field VARCHAR,tag VARCHAR)")
    db.executemany("INSERT INTO operating_tag_candidates VALUES (?,?)", [
        (field, tag) for field, tags in {"operating_income": ("OperatingIncomeLoss",),
                                         **OPERATING_FALLBACK_TAGS}.items() for tag in tags
    ])
    db.execute("""
        CREATE TABLE c2_tag_coverage AS
        SELECT e.field,e.tag,o.taxonomy,coalesce(o.observations,0) AS observations,
               coalesce(o.issuers,0) AS issuers,
               CASE WHEN o.observations IS NULL THEN 'NOT VERIFIED' ELSE 'observed' END AS status
        FROM operating_tag_candidates e LEFT JOIN b2_tag_coverage o USING(field,tag);
    """)
