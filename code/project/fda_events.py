"""
S4 events: novel FDA approvals (NME NDAs and new BLAs, openFDA class TYPE 1) since 2015,
mapped to the ticker of the company that held the approval ON THE APPROVAL DATE.

openFDA lists the CURRENT sponsor, not the one at approval, so the map is per approval:
  1. code/project/fda_sponsor_tickers.csv  (date, brand -> ticker, first, note): written by hand
     before any returns were computed. This covers every non-big-pharma approval and the big-pharma
     approvals that a smaller listed company actually won.
  2. BIG below: default parent ticker for big sponsors (never a "first" approval).

Input: openFDA bulk file data/raw/openfda/drugsfda.json.zip (download.open.fda.gov).
Run:   python code/project/fda_events.py   -> data/fda/novel_events.csv and coverage numbers
Educational only. Not investment advice.
"""
from __future__ import annotations

import json
import pathlib
import zipfile

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "openfda" / "drugsfda.json.zip"
MAP = pathlib.Path(__file__).with_name("fda_sponsor_tickers.csv")
OUT = ROOT / "data" / "fda"

BIG = {  # sponsor-name prefix -> US-listed parent ticker ("" = not exchange-listed in the US)
    "ABBVIE": "ABBV", "ALNYLAM": "ALNY", "AMGEN": "AMGN", "ASTELLAS": "", "ASTRAZENECA": "AZN", "BAYER": "",
    "BIOGEN": "BIIB", "BIOMARIN": "BMRN", "BOEHRINGER": "", "BRISTOL": "BMY", "CELGENE": "CELG", "CHIESI": "",
    "DAIICHI": "", "EISAI": "", "ELI LILLY": "LLY", "EMD SERONO": "", "GENENTECH": "", "GENZYME": "SNY",
    "GILEAD": "GILD", "GLAXO": "GSK", "HOFFMANN": "", "INCYTE": "INCY", "IONIS": "IONS", "IPSEN": "",
    "JANSSEN": "JNJ", "JAZZ": "JAZZ", "KYOWA": "", "MERCK SHARP": "MRK", "MSD": "MRK", "NOVARTIS": "NVS",
    "NOVO": "NVO", "OTSUKA": "", "PFIZER": "PFE", "REGENERON": "REGN", "RENGENERON": "REGN", "SANOFI": "SNY",
    "SERVIER": "", "SHIONOGI": "", "SUN PHARM": "", "TAIHO": "", "TAKEDA": "TAK", "TEVA": "TEVA", "UCB": "",
    "VERTEX": "VRTX", "VIIV": "GSK", "WYETH": "PFE",
}
NOVEL = ("TYPE 1", "TYPE 1/4")


def novel_approvals(since: str = "1900-01-01") -> pd.DataFrame:
    z = zipfile.ZipFile(RAW)
    apps = json.loads(z.read(z.namelist()[0]))["results"]
    rows = []
    for a in apps:
        an = a.get("application_number", "")
        if not an.startswith(("NDA", "BLA")):
            continue
        for s in a.get("submissions", []):
            if s.get("submission_type") == "ORIG" and s.get("submission_status") == "AP" \
                    and s.get("submission_class_code") in NOVEL:
                rows.append({"date": pd.to_datetime(s.get("submission_status_date"), format="%Y%m%d", errors="coerce"),
                             "application": an, "sponsor_now": a.get("sponsor_name"),
                             "brand": ", ".join(sorted({p.get("brand_name", "") for p in a.get("products", [])}))})
    df = pd.DataFrame(rows).dropna(subset=["date"]).drop_duplicates(["date", "application"])
    return df[df.date >= since].sort_values("date").reset_index(drop=True)


def build(since: str = "2015-01-01") -> pd.DataFrame:
    df = novel_approvals(since)
    m = pd.read_csv(MAP, parse_dates=["date"], dtype={"ticker": str}, keep_default_na=False)
    tick, first, note, how = [], [], [], []
    for r in df.itertuples():
        hit = m[(m.date == r.date) & m.brand.map(lambda b: r.brand.upper().startswith(b.upper()))]
        if len(hit):
            h = hit.iloc[0]
            tick.append(h.ticker); first.append(int(h["first"]) if str(h["first"]).strip() else 0)
            note.append(h.note); how.append("manual map")
        else:
            p = next((k for k in BIG if r.sponsor_now.upper().startswith(k)), None)
            tick.append(BIG[p] if p else None); first.append(0)
            note.append("" if p else "UNMAPPED"); how.append("big-sponsor rule" if p else "unmapped")
    df["ticker"], df["first"], df["note"], df["mapped_by"] = tick, first, note, how
    return df


def checks(ev: pd.DataFrame) -> list[str]:
    """Consistency checks on the hand-made map (printed, never silently 'fixed')."""
    out = []
    un = ev[ev.mapped_by == "unmapped"]
    if len(un):
        out.append(f"{len(un)} approvals unmapped: " + "; ".join(f"{d:%Y-%m-%d} {s} {b}" for d, s, b in zip(un.date, un.sponsor_now, un.brand)))
    f = ev[ev["first"] == 1]
    for t, g in f.groupby("ticker"):
        if g.date.nunique() > 1:
            out.append(f"{t}: more than one 'first' date {list(g.date.dt.date.unique())}")
        earlier = ev[(ev.ticker == t) & (ev.date < g.date.min())]
        if len(earlier):
            out.append(f"{t}: marked first on {g.date.min().date()} but has an earlier mapped approval {earlier.date.min().date()}")
    old = novel_approvals("1900-01-01")
    old = old[old.date < "2015-01-01"]
    for t, g in f.groupby("ticker"):
        names = set(ev[ev.ticker == t].sponsor_now.str.upper().str.split().str[0])
        hit = old[old.sponsor_now.str.upper().str.split().str[0].isin(names - {"THE", "US", "UNIV", "HONG"})]
        if len(hit):
            out.append(f"{t}: pre-2015 novel approval under a similar sponsor name: "
                       + "; ".join(f"{d:%Y} {s} {b}" for d, s, b in zip(hit.date, hit.sponsor_now, hit.brand)))
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    ev = build()
    ev.to_csv(OUT / "novel_events.csv", index=False)
    print(f"{len(ev)} novel approvals 2015+: mapped to a US-listed ticker {(ev.ticker.fillna('') != '').sum()}, "
          f"'first' approvals {int(ev['first'].sum())}")
    for c in checks(ev):
        print("CHECK:", c)
