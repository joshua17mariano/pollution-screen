"""Render a hash-linked review from completed aggregate checkpoints."""

import csv
from datetime import datetime
from pathlib import Path


LABELS={1:"A1 and lock provenance",2:"Universe, coverage and T1",3:"Secondary tests and T5",
        4:"Robustness",5:"Placebo"}
TITLES={
    "universe_coverage":"Universe and coverage by formation","headline":"T1 headline and S and U",
    "secondary":"Secondary regression tests","enforcement_event_windows":"T4 descriptive event windows",
    "t5_filings_only":"T5 filings-only restatement","robustness":"Robustness",
    "placebo":"Placebo distributions","market_inputs":"Market input counts",
}


def cell(value):
    if value in ("NULL",None,""):
        return "NULL"
    try:
        if "." in value or "e-" in value or "e+" in value:
            return format(float(value),".6g")
    except (ValueError,TypeError):
        pass
    return str(value).replace("|","&#124;")


def table(title,cols,rows):
    def line(items):
        return "| "+" | ".join(cell(x) for x in items)+" |"
    return "\n".join([f"### {title}","",line(cols),line(["---"]*len(cols)),
                       *(line(r.get(c) for c in cols) for r in rows)])


def render_review(manifest,output,lock):
    completed={1,*manifest["complete"]}
    parts=["# Phase 4c locked analysis",
           "The tables report the preregistered statistics and decision outputs. NULL marks an unavailable or inapplicable statistic. "
           "Every return estimate uses the frozen private cache. T5 uses filings only.",
           "## Checkpoints"]
    parts.extend(f"- Stage {stage}, {name} {'completed' if stage in completed else 'NOT STARTED'}."
                 for stage,name in LABELS.items())
    parts.append("## A1 tag and hashes")
    parts.extend(f"- {key.replace('_',' ')} `{value}`." for key,value in manifest["tags"].items())
    parts.append("The locked T1 conditions are lower 95 percent annual-alpha bound above "
                 f"{lock['margin_annual_percent']:.1f}% and interval exclusion of the {lock['reference_annual_percent']:.1f}% reference. "
                 "A1 applies window-restricted R6 to the primary analysis. [A1 amendment](../preregistration/amendment_A1.yaml) · [Original lock](../../lock.yaml)")
    parts.append("## Frozen configuration and factor provenance")
    parts.extend(f"- {key.replace('_',' ')} `{value}`." for key,value in manifest["inputs"].items())
    parts.append(f"- Result-affecting source SHA-256 `{manifest['tooling_sha256']}`.")
    parts.append("Both factor vintages are stamped on every CSV row. The common return calendar excludes the capture month. "
                 "The ten unresolved Yahoo symbols and uncached robustness-only candidates are unpriced. "
                 "Issuer identity over time and historical enforcement snapshot availability are NOT VERIFIED.")
    regression=["scenario","series","months","first_month","last_month","annual_alpha_pct","ci_lower_pct","ci_upper_pct",
                "tracking_error_annual_pct","max_drawdown_difference_pct_points","beta_Mkt-RF","beta_SMB","beta_HML",
                "beta_RMW","beta_CMA","minimum_detectable_annual_pct","alpha_p_value","holm_p_value",
                "passes_locked_margin","excludes_locked_reference","status"]
    for stage in manifest["complete"]:
        parts.append(f"## Stage {stage}. {LABELS[stage]}")
        for name,sha in manifest["hashes"][str(stage)].items():
            stem=Path(name).stem
            with (output/name).open(newline="") as stream:
                reader=csv.DictReader(stream)
                rows=list(reader)
                available=reader.fieldnames
            cols=[c for c in available if c not in {"data_mode","ff5_last_modified","momentum_last_modified"}]
            if stem=="headline" or stem=="secondary":
                cols=regression
            elif stem=="robustness":
                cols=["scenario","series","identity_policy","months","first_month","last_month","annual_alpha_pct",
                      "ci_lower_pct","ci_upper_pct","minimum_detectable_annual_pct",
                      "passes_locked_margin","excludes_locked_reference","status"]
                parts.append(f"The full robustness CSV reports all {len(rows)} estimates and nulls with flags, "
                             "factor betas, tracking error, drawdown, p-values and detectable returns. The display gives T1 and the "
                             "T2 strict-rule and T4 90-day counterparts.")
                rows=[r for r in rows if r["series"]=="T1"
                      or (r["series"]=="T2" and r["scenario"].startswith("strict_m3"))
                      or (r["series"]=="T4" and r["scenario"].startswith("enforcement_lag_90"))]
            elif stem=="universe_coverage":
                cols=["formation","comparison_set","ticker_holders","held_out_by_r6","unpriced_no_ticker_or_history",
                      "U_priced_at_formation","U_included","U_formation_price_drops","U_series_end_exits","U_gap_exits",
                      "S_priced_at_formation","S_included","S_formation_price_drops","S_series_end_exits","S_gap_exits","months"]
            elif stem=="enforcement_event_windows":
                cols=["fill_enabled","assessed_threshold","event_month_offset","events_in_stratum","event_observations",
                      "mean_event_excess_pct","months","first_month","last_month"]
            elif stem=="t5_filings_only":
                cols=["filing_table","fill_enabled","coverage_reason","coverage_detail","score_fifth","issuers",
                      "item_1_03_issuers","altman_covered"]
            elif stem=="placebo":
                cols=["fill_enabled","months","first_month","last_month","draws","estimated_draws","seed","mean_alpha_pct",
                      "sd_alpha_pct","median_alpha_pct","percentile_2_5_pct","percentile_97_5_pct"]
            parts.append(table(TITLES[stem],cols,rows))
            parts.append(f"CSV SHA-256 `{sha}`. [Full {stem.replace('_',' ')} CSV](../../outputs/analysis_4c/{name})")
    parts.append("## Power statements")
    parts.append("The smallest detectable annual active return is reported beside every estimated regression. "
                 "It uses residual volatility, sample length, two-sided 5 percent size and 80 percent power. "
                 "T4 event-window means are descriptive. T5 is filings-only. Placebo summaries describe the 1,000 shuffled estimates in each fill setting.")
    if manifest.get("validation"):
        parts.append("## Tests")
        parts.append(manifest["validation"]["summary"] + " The reproducibility fixture re-rendered headline summary bytes from cached invented portfolios.")
    parts.append("## Run note")
    elapsed=(datetime.fromisoformat(manifest.get("updated_utc",manifest["started_utc"]))-
             datetime.fromisoformat(manifest["started_utc"])).total_seconds()
    parts.append(f"Run started {manifest['started_pacific']} Pacific time. Elapsed through the last checkpoint {elapsed:.1f} seconds. "
                 "Credit usage is NOT VERIFIED. The market loaders used the cache-only mode. No Yahoo, French Data Library or SEC requests "
                 "were made by this analysis. WRDS and CRSP were not accessed. Delisting-aware analysis is NOT STARTED.")
    parts.append("T4 counts distinct issuer and settlement-entered date pairs in the common calendar with prior December comparison membership. "
                 "If several linked cases share a date, each threshold includes the event when any available assessed component sum reaches it. "
                 "Offset mean excess returns use available event-month observations.")
    return ("\n\n".join(parts)+"\n").encode()
