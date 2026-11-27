"""Counterfactual identity rules for a dates-only diagnostic."""

from collections import defaultdict
from .identity_dates import WINDOW_START
from .security import series_identity_flag


RULES = ("R0","R1","R2","R3","R4","R5","R6","R7")
GROUPINGS = ("primary","division_merge")
GAPS = ("1","2 to 3","4 to 5","more than 5")
ENDS_GAPS = ("1","2 to 3","more than 3")
REASONS = (
    ("starts_before_first_10k",GAPS),("starts_before_first_filing",GAPS),
    ("ends_before_last_10k",ENDS_GAPS),("starts_after_first_10k",GAPS),
    ("no_overlap",()),("starts_before_2010",()),("pre_2010_start_only",()),("other_post_last_10k",()),
)


def gap_bin(value, ends=False):
    if value == 1:
        return "1"
    if value <= 3:
        return "2 to 3"
    if ends:
        return "more than 3"
    return "4 to 5" if value<=5 else "more than 5"


def window(dates, cutoff):
    return tuple(d for d in dates if WINDOW_START<=d<cutoff)


def flags(dates, filings, cutoff):
    if not dates or filings.first_10k is None or filings.last_10k is None:
        return None
    first,last=dates[0].year,dates[-1].year
    a,b=filings.first_10k,filings.last_10k
    no_overlap = not any(a<=d.year<=b for d in dates)
    r0 = series_identity_flag(dates[0],dates[-1],a,b)=="possible ticker reuse"
    r2 = first<a-5 or no_overlap
    r3 = r2 or last<b-3
    restricted = window(dates,cutoff)
    r6 = (not any(a-1<=d.year<=b+1 for d in restricted)
          or (bool(restricted) and (
              (a>=2011 and restricted[0].year<a-1) or (b>=2011 and restricted[-1].year<b-3)
          )))
    return dict(zip(RULES,(r0,no_overlap,r2,r3,r3 and filings.complete,r0,r6,r6 and filings.complete)))


def reasons(dates, filings, cutoff):
    first,last=dates[0].year,dates[-1].year
    a,b=filings.first_10k,filings.last_10k
    result = set()
    for key,value in (
        ("starts_before_first_10k",a-first),
        ("starts_before_first_filing",filings.first_filing-first if filings.first_filing is not None else 0),
        ("ends_before_last_10k",b-last),
        ("starts_after_first_10k",first-a),
    ):
        if value>0:
            result.add((key,"all"))
            result.add((key,gap_bin(value,ends=key=="ends_before_last_10k")))
    if not any(a<=d.year<=b for d in dates):
        result.add(("no_overlap","all"))
    if dates[0]<WINDOW_START:
        result.add(("starts_before_2010","all"))
        restricted=window(dates,cutoff)
        if restricted and series_identity_flag(restricted[0],restricted[-1],a,b)=="within filing-year bounds":
            result.add(("pre_2010_start_only","all"))
    if last>b+1 or first>b+1:
        result.add(("other_post_last_10k","all"))
    return result


def index_memberships(memberships):
    result=defaultdict(set)
    for key,ciks in memberships.items():
        for cik in ciks:
            result[cik].add(key)
    return result


def affected_counts(pairs,index, group=None):
    formations = {
        (cik,day) for _,cik in pairs for day,g,fill in index[cik] if group is None or (g==group and fill)
    }
    return {"histories":len({ticker for ticker,cik in pairs if group is None
                              or any(g==group and fill for _,g,fill in index[cik])}),
            "issuer_formations":len(formations)}


def reason_counts(histories, candidates, filings, memberships, cutoff):
    by_reason=defaultdict(set)
    symbols=defaultdict(set)
    flagged=set()
    for candidate in candidates:
        symbols[candidate.cik].add(candidate.ticker)
        ds=histories.get(candidate.ticker,())
        checked=flags(ds,filings[candidate.cik],cutoff)
        if checked and checked["R0"]:
            pair=(candidate.ticker,candidate.cik)
            flagged.add(pair)
            for reason in reasons(ds,filings[candidate.cik],cutoff):
                by_reason[reason].add(pair)
    rows=[]
    index=index_memberships(memberships)
    for reason,bins in REASONS:
        for key in ("all",*bins):
            rows.append({"reason":reason,"bin":key,**affected_counts(by_reason[reason,key],index)})
    summary={
        **affected_counts(flagged,index),
        "flagged_candidate_issuers":len({cik for _,cik in flagged}),
        "histories_belonging_to_multi_ticker_issuer":len({ticker for ticker,cik in flagged if len(symbols[cik])>1}),
        "histories_belonging_to_incomplete_filing_list":len({ticker for ticker,cik in flagged if not filings[cik].complete}),
        "flagged_issuers_missing_earliest_filing":len({cik for _,cik in flagged if filings[cik].first_filing is None}),
    }
    return rows,summary


def calibrate(histories, candidates, filings, memberships, cutoff, baseline):
    index=index_memberships(memberships)
    flagged={rule:set() for rule in RULES}
    selected={rule:{} for rule in RULES}
    for c in sorted(candidates,key=lambda c:(c.cik,c.national is not True,c.ticker)):
        ds=histories.get(c.ticker,())
        checked=flags(ds,filings[c.cik],cutoff)
        if checked is None:
            continue
        for rule,conflict in checked.items():
            if conflict:
                flagged[rule].add((c.ticker,c.cik))
            if not c.collision and (not conflict or rule=="R5"):
                eligible = window(ds,cutoff) if rule in ("R6","R7") else tuple(d for d in ds if d<cutoff)
                if eligible:
                    selected[rule].setdefault(c.cik,set(eligible))
    summaries=[]
    for rule in RULES:
        counts = {}
        for g in GROUPINGS:
            values=affected_counts(flagged[rule],index,g)
            counts.update({f"{g}_{key}":value for key,value in values.items()})
        relevant={pair for pair in flagged[rule] if any(fill for _,_,fill in index[pair[1]])}
        summaries.append({"rule":rule,"histories":len({ticker for ticker,_ in relevant}),**counts,
                          "date_based_holdout":"none" if rule=="R5" else "applied"})
    coverage=[]
    for (day,g,fill),ciks in sorted(memberships.items()):
        if not fill:
            continue
        previous=baseline[day,g,fill]
        dec=day.replace(day=1)
        for rule in RULES:
            cleared=sum(dec in selected[rule].get(cik,()) for cik in ciks)
            coverage.append({"formation_date":day,"grouping":g,"rule":rule,"ticker_issuers":len(ciks),
                             "usable_december":cleared,"share_pct":100*cleared/len(ciks) if ciks else None,
                             "phase_4b":previous,"difference_from_4b":cleared-previous})
    return summaries,coverage
