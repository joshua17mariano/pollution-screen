"""Aggregate reports and sensitivity scenarios for signal design review."""

from .rules import config_hash


REVIEW_EXPORTS = {
    "s1_currency_coverage": "currency, ry NULLS FIRST",
    "s1_currency_eligibility": "formation_date, usd_only",
}


def review_hash(config: dict, **scenario) -> str:
    return config_hash({"build": config, "review_scenario": scenario})


def report_currency(db, config: dict) -> None:
    digits = int(config["groups"]["sic_digits"])
    hashes = [
        review_hash(config, signal="M2", grouping="primary", usd_only=policy)
        for policy in (False, True)
    ]
    db.execute("""
        CREATE TABLE s1_currency_coverage AS
        SELECT revenue_unit AS currency,ry,count(*) AS issuer_years,count(DISTINCT cik) AS issuers,
               ?::VARCHAR AS config_sha256
        FROM issuer_year WHERE revenue_non_usd
        GROUP BY GROUPING SETS ((revenue_unit,ry),(revenue_unit),());
    """, [config_hash(config)])
    db.execute(f"""
        CREATE TABLE s1_currency_eligibility AS
        WITH counts AS (
            SELECT ry,
                   count(*) AS unrestricted,
                   count(*) FILTER (WHERE NOT revenue_non_usd) AS usd
            FROM issuer_year
            WHERE valid_link AND revenue_available_by_formation AND positive_pounds AND revenue>0
              AND availability_date<formation_date AND regexp_full_match(sic2,'[0-9]{{{digits}}}')
            GROUP BY ry
        )
        SELECT c.ry,c.formation_date,p.usd_only,
               coalesce(CASE WHEN p.usd_only THEN n.usd ELSE n.unrestricted END,0) AS eligible_issuers,
               p.config_sha256
        FROM reporting_calendar c LEFT JOIN counts n USING(ry)
        CROSS JOIN (VALUES (false,?::VARCHAR),(true,?::VARCHAR)) p(usd_only,config_sha256)
    """, hashes)
