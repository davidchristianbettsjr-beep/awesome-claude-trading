"""
Innovation / policy signals from official, free, keyless government APIs.

  fda_approvals(start, end)      new drug & biologic approvals (openFDA, CDER)
  big_contracts(start, end)      largest federal contract awards (USAspending.gov)
  federal_register(start, end)   significant final rules + executive orders

Timing caveats (important for backtests):
  * openFDA is updated weekly; the approval itself is public the same day via FDA press
    releases and company announcements, so treat the approval DATE as the public date.
  * USAspending: Department of Defense contract data is published with a ~90-day delay.
    The timely source for DoD is the daily contract announcement on defense.gov.
  * Federal Register: the publication date is the public date.

Run:  python code/project/innovation.py
Educational only. Not investment advice.
"""
from __future__ import annotations

import time

import pandas as pd
import requests

H = {"User-Agent": "Mozilla/5.0 (personal research script)"}


def fda_approvals(start: str, end: str) -> pd.DataFrame:
    """Original NDA/BLA approvals between start and end (YYYY-MM-DD). Generics (ANDA) excluded."""
    s, e = start.replace("-", ""), end.replace("-", "")
    q = (f'submissions.submission_type:"ORIG" AND submissions.submission_status:"AP" '
         f'AND submissions.submission_status_date:[{s} TO {e}]')
    rows, skip = [], 0
    while True:
        r = requests.get("https://api.fda.gov/drug/drugsfda.json",
                         params={"search": q, "limit": 100, "skip": skip}, headers=H, timeout=60)
        if r.status_code != 200:
            break
        res = r.json().get("results", [])
        for a in res:
            app = a.get("application_number", "")
            if not app.startswith(("NDA", "BLA")):
                continue
            for sub in a.get("submissions", []):
                d = sub.get("submission_status_date", "")
                if sub.get("submission_type") == "ORIG" and sub.get("submission_status") == "AP" and s <= d <= e:
                    rows.append({"date": pd.to_datetime(d), "sponsor": a.get("sponsor_name"),
                                 "brand": ", ".join(sorted({p.get("brand_name", "") for p in a.get("products", [])})),
                                 "ingredient": ", ".join(sorted({i.get("name", "") for p in a.get("products", [])
                                                                 for i in p.get("active_ingredients", [])}))[:60],
                                 "application": app,
                                 # TYPE 1 = new molecular entity (a genuinely new drug)
                                 "class": sub.get("submission_class_code"),
                                 "priority": sub.get("review_priority")})
        skip += 100
        if len(res) < 100:
            break
        time.sleep(0.3)
    return pd.DataFrame(rows).drop_duplicates().sort_values("date", ascending=False)


def big_contracts(start: str, end: str, min_amount: float = 100e6, limit: int = 60) -> pd.DataFrame:
    """Largest contract awards (types A-D) with an action date in the window."""
    body = {
        "filters": {"time_period": [{"start_date": start, "end_date": end}],
                    "award_type_codes": ["A", "B", "C", "D"],
                    "award_amounts": [{"lower_bound": min_amount}]},
        "fields": ["Award ID", "Recipient Name", "Award Amount", "Awarding Agency",
                   "Awarding Sub Agency", "Description", "Start Date"],
        "sort": "Award Amount", "order": "desc", "limit": limit, "page": 1,
    }
    r = requests.post("https://api.usaspending.gov/api/v2/search/spending_by_award/", json=body,
                      headers=H, timeout=120)
    r.raise_for_status()
    return pd.DataFrame(r.json().get("results", []))


def federal_register(start: str, end: str) -> pd.DataFrame:
    """Significant final rules and executive orders published in the window."""
    out = []
    for cond in ({"conditions[type][]": "RULE", "conditions[significant]": "1"},
                 {"conditions[type][]": "PRESDOCU", "conditions[presidential_document_type][]": "executive_order"}):
        params = {**cond, "conditions[publication_date][gte]": start, "conditions[publication_date][lte]": end,
                  "per_page": 100, "order": "newest",
                  "fields[]": ["title", "publication_date", "agencies", "type", "html_url", "abstract"]}
        r = requests.get("https://www.federalregister.gov/api/v1/documents.json", params=params, headers=H, timeout=60)
        r.raise_for_status()
        for d in r.json().get("results", []):
            out.append({"date": d.get("publication_date"), "type": d.get("type"),
                        "agency": "; ".join(a.get("name", "") for a in d.get("agencies") or [] if a.get("name"))[:60],
                        "title": d.get("title"), "url": d.get("html_url")})
    return pd.DataFrame(out)


if __name__ == "__main__":
    pd.set_option("display.width", 220); pd.set_option("display.max_colwidth", 90)
    end = str(pd.Timestamp.today().date())
    print("=== FDA new drug / biologic approvals since 2026-09-01")
    print(fda_approvals("2026-09-01", end).to_string(index=False))
    print("\n=== Largest federal contracts, last 90 days (action date)")
    print(big_contracts(str((pd.Timestamp.today() - pd.Timedelta(days=90)).date()), end).to_string(index=False))
    print("\n=== Federal Register: significant rules + executive orders, last 45 days")
    print(federal_register(str((pd.Timestamp.today() - pd.Timedelta(days=45)).date()), end).to_string(index=False))
