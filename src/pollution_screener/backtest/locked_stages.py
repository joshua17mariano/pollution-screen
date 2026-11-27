"""Analysis stages. Only aggregate results leave the private checkpoint."""

from datetime import date
from math import fsum

from .events import month_offset
from .placebo import placebo_distribution
from .portfolio import PORTFOLIOS, assignments, build_portfolios, formation_months, portfolio_flags
from .regression import regress_portfolios


HEADLINE=("T1","S","U")
SECONDARY=("T2","T3","T3_T1_reverse","T4","clean","dirty","improver","worsener","enforcement","no_enforcement")


def bounds(periods):
    return {"months":len(periods),"first_month":min(periods,default=None),"last_month":max(periods,default=None)}


def headline_rows(series, inputs, lock, scenario):
    return regress_portfolios(series,inputs.factor_months,lock,scenario,"real",labels=HEADLINE,long_only_decision=True)


def portfolios(inputs, scenario, policy, names=PORTFOLIOS):
    return build_portfolios(inputs.formations[scenario.name],inputs.policies[policy],scenario,
                            max(inputs.factor_months),"real",portfolio_names=names)[:2]


def exit_reasons(initial, holding, prices):
    tail=gaps=0
    for cik in initial:
        periods=prices[cik]
        first_missing=next((d for d in holding if d not in periods),None)
        if first_missing:
            if first_missing>max(periods):
                tail+=1
            else:
                gaps+=1
    return tail,gaps


def stage_headline(inputs, lock, private):
    scenario,policy=inputs.scenarios[0]
    series,counts=portfolios(inputs,scenario,policy,("U","S"))
    if not series["T1"]:
        raise ValueError("Missing headline spread")
    private["headline"]=series
    keyed={(r["formation"],r["portfolio"]):r for r in counts}
    coverage=[]
    quotes=inputs.policies[policy]
    identity=inputs.identity
    for formation,members in sorted(inputs.formations[scenario.name].items()):
        names=assignments(members,scenario)
        universe=names["U"]
        year_months=formation_months(formation,max(inputs.factor_months))
        december=formation.replace(day=1)
        row={**portfolio_flags(scenario,"real"),"formation":formation,"comparison_set":len(universe),
             "ticker_holders":len(universe&identity["ticker_holders"]),
             "r6_flagged_candidate_issuers":len(universe&identity["flagged"]),
             "held_out_by_r6":sum(cik in identity["flagged"] and cik not in quotes for cik in universe),
             "unpriced_no_ticker_or_history":len(universe-identity["returned"])}
        for key in ("U","S"):
            started={cik for cik in names[key] if december in quotes.get(cik,{})}
            tail,gaps=exit_reasons(started,year_months,quotes)
            item=keyed[formation,key]
            if tail+gaps!=item["exited"]:
                raise ValueError("Exit reconciliation failed")
            row.update({f"{key}_priced_at_formation":item["started"],f"{key}_included":item["started"],
                        f"{key}_formation_price_drops":item["no_formation_price"],
                        f"{key}_series_end_exits":tail,f"{key}_gap_exits":gaps})
        row.update(bounds({m for m in year_months if m in inputs.factor_months and m in series["U"]}))
        coverage.append(row)
    return {"universe_coverage":coverage,"headline":headline_rows(series,inputs,lock,scenario),
            "market_inputs":[{**bounds(inputs.factor_months),**{k:v for k,v in identity.items() if isinstance(v,int)}}]}


def event_windows(inputs, scenario):
    factors=inputs.factor_months
    prices=inputs.policies["R6"]
    groups={day:{m.cik for m in members} for day,members in inputs.formations[scenario.name].items()}
    events=[(cik,day,assessed) for cik,day,assessed in inputs.events[scenario.fill]
            if cik in groups.get(date(day.year-1,12,31),set()) and day.replace(day=1) in factors]
    result=[]
    for cutoff in (0,100000,1000000):
        selected=[(cik,day) for cik,day,penalty in events if cutoff==0 or (penalty is not None and penalty>=cutoff)]
        for offset in range(-3,4):
            observations=[]
            months=set()
            for cik,day in selected:
                current=month_offset(day,offset)
                prior=month_offset(current,-1)
                q=prices.get(cik,{})
                if current in factors and current in q and prior in q:
                    observations.append(q[current]/q[prior]-1-factors[current]["RF"])
                    months.add(current)
            result.append({**portfolio_flags(scenario,"real"),**bounds(months),"assessed_threshold":cutoff,
                           "event_month_offset":offset,"events_in_stratum":len(selected),
                           "event_observations":len(observations),
                           "mean_event_excess_pct":100*fsum(observations)/len(observations) if observations else None})
    return result


def stage_secondary(inputs,lock,private):
    scenario,policy=inputs.scenarios[0]
    series,_=portfolios(inputs,scenario,policy,tuple(p for p in PORTFOLIOS if p not in ("U","S")))
    series.update(private["headline"])
    series["T3_T1_reverse"]={m:-a for m,a in series["T1"].items()}
    rows=regress_portfolios(series,inputs.factor_months,lock,scenario,"real",labels=SECONDARY)
    for row in rows:
        if row["series"]=="T2":
            row["eligible_M3_formations"]=sum(any(m.m3_change is not None for m in members)
                                           for members in inputs.formations[scenario.name].values())
    events=[]
    for s,_ in inputs.scenarios[:2]:
        events.extend(event_windows(inputs,s))
    return {"secondary":rows,"enforcement_event_windows":events,
            "t5_filings_only":[{**bounds(set()),"status":"filings only",**r} for r in inputs.filings]}


def stage_robustness(inputs,lock,private):
    results=[]
    for scenario,policy in inputs.scenarios[1:]:
        series,_=portfolios(inputs,scenario,policy)
        if scenario.name=="primary_no_fill":
            private["no_fill_U"]=series["U"]
        results.extend({"identity_policy":policy,**r} for r in
                       regress_portfolios(series,inputs.factor_months,lock,scenario,"real"))
    return {"robustness":results}


def stage_placebo(inputs,lock,private):
    result=[]
    for scenario,_ in inputs.scenarios[:2]:
        baseline=private["headline"]["U"] if scenario.fill else private["no_fill_U"]
        stats=placebo_distribution(inputs.formations[scenario.name],inputs.policies["R6"],inputs.factor_months,
                                   baseline,scenario,"real")
        # The placebo is aligned with the unchanged U sample. Retain the
        # dates of this design even when a draw lacks a fitted intercept.
        result.append({**bounds(set(baseline)&inputs.factor_months.keys()),**stats})
    return {"placebo":result}
