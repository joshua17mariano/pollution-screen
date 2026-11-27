"""One read-only Yahoo retry for absent cache histories, recording counts only."""

from collections import Counter,defaultdict
from time import sleep

from .lock import assert_locked
from .market_capture import ProxyBlocked,yahoo_batch_downloader


def missing_counts(missing,candidates,memberships):
    links=defaultdict(set)
    for candidate in candidates:
        if candidate.ticker in missing:
            links[candidate.cik].add(candidate.ticker)
    rows=[]
    for (formation,grouping,fill),ciks in sorted(memberships.items()):
        affected=ciks&links.keys()
        distinct=set().union(*(links[cik] for cik in affected))
        rows.append({"formation_date":formation,"grouping":grouping,"fill_enabled":fill,
                     "affected_issuers":len(affected),"missing_histories":len(distinct)})
    return rows


def retry_missing_dates(root,missing,cached,*,fetch=None,pause=sleep):
    assert_locked(root)
    if set(missing)&cached.keys():
        raise ValueError("Refusing a Yahoo retry for an existing history")
    if not missing:
        return [],[]
    downloader=yahoo_batch_downloader(root,dates_only=True) if fetch is None else fetch
    status=Counter()
    blocks=[]
    symbols=sorted(missing)
    for i,symbol in enumerate(symbols):
        if i:
            pause(1)
        try:
            dates=downloader(symbol)
        except ProxyBlocked as error:
            blocks.append({"host":error.host,"error":error.error})
            status["proxy_denied"]+=1
            status["not_attempted"]+=len(symbols)-i-1
            break
        except Exception as error:
            status[type(error).__name__]+=1
        else:
            status["dates_received" if dates else "empty"]+=1
    return [{"retry_outcome":outcome,"histories":count} for outcome,count in sorted(status.items()) if count],blocks
