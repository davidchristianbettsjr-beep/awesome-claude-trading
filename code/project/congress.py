"""
Congressional stock trades from OFFICIAL House disclosures (STOCK Act Periodic
Transaction Reports, "PTRs"), plus current committee seats.

Sources
  * House Clerk yearly index:  disclosures-clerk.house.gov/public_disc/financial-pdfs/<YEAR>FD.zip
  * House PTR PDFs:            disclosures-clerk.house.gov/public_disc/ptr-pdfs/<YEAR>/<DocID>.pdf
  * Committee seats:           github.com/unitedstates/congress-legislators (public-domain data)

What is NOT here (yet)
  * Senate PTRs. The Senate eFD site requires accepting a legal statement before
    searching; that is the owner's decision, not the code's.
  * Scanned/handwritten House filings (DocIDs starting with 8 or 9): images, not text.

Legal note: 5 U.S.C. app. § 105(c) makes it unlawful to obtain or use these reports
for any commercial purpose (other than news media), for credit ratings, or for
soliciting money. This code is for personal, educational research only.

Timing (the whole point of the delay test):
  transaction date  -> what the member did (NOT tradable for us)
  filing date       -> when the report became public
  first tradable    -> the OPEN of the next trading day after the filing date

Educational only. Not investment advice.
"""
from __future__ import annotations

import io
import json
import pathlib
import re
import sys
import time
import xml.etree.ElementTree as ET
import zipfile

import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "house"
OUT = ROOT / "data" / "congress"
HOUSE = "https://disclosures-clerk.house.gov/public_disc"
LEG = "https://raw.githubusercontent.com/unitedstates/congress-legislators/gh-pages"
UA = {"User-Agent": "Mozilla/5.0 (personal research script)"}

# --------------------------------------------------------------------------- House index
def house_index(years) -> pd.DataFrame:
    """All House PTR filings for the given years (one row per filing)."""
    rows = []
    RAW.mkdir(parents=True, exist_ok=True)
    for y in years:
        z = RAW / f"{y}FD.zip"
        if not z.exists() or (y >= pd.Timestamp.today().year and time.time() - z.stat().st_mtime > 6 * 3600):
            r = requests.get(f"{HOUSE}/financial-pdfs/{y}FD.zip", headers=UA, timeout=120)
            r.raise_for_status()
            z.write_bytes(r.content)
        root = ET.fromstring(zipfile.ZipFile(z).read(f"{y}FD.xml"))
        for m in root:
            d = {c.tag: (c.text or "").strip() for c in m}
            if d.get("FilingType") == "P":
                rows.append(d)
    df = pd.DataFrame(rows)
    df["filing_date"] = pd.to_datetime(df["FilingDate"])
    df["state"] = df["StateDst"].str[:2]
    df["district"] = pd.to_numeric(df["StateDst"].str[2:], errors="coerce")
    df["member"] = (df["First"] + " " + df["Last"]).str.strip()
    df["electronic"] = df["DocID"].str.startswith("2")
    return df.rename(columns={"DocID": "doc_id", "Year": "year", "Last": "last", "First": "first"})[
        ["doc_id", "year", "member", "first", "last", "state", "district", "filing_date", "electronic"]]


def fetch_house_pdfs(index: pd.DataFrame, delay: float = 0.4, verbose: bool = True) -> int:
    """Download (and cache) the PDFs for electronic filings. Polite: one request every `delay` s."""
    S = requests.Session(); S.headers.update(UA)
    n = 0
    todo = index[index.electronic]
    for i, r in enumerate(todo.itertuples()):
        p = RAW / "pdf" / str(r.year) / f"{r.doc_id}.pdf"
        if p.exists() and p.stat().st_size > 0:
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(3):
            try:
                resp = S.get(f"{HOUSE}/ptr-pdfs/{r.year}/{r.doc_id}.pdf", timeout=60)
                if resp.status_code == 200 and resp.content[:4] == b"%PDF":
                    p.write_bytes(resp.content); n += 1
                break
            except requests.RequestException:
                time.sleep(2 ** attempt)
        time.sleep(delay)
        if verbose and n and n % 100 == 0:
            print(f"  downloaded {n} PDFs ({i+1}/{len(todo)})", flush=True)
    return n


# --------------------------------------------------------------------------- House PDF parser
TX = re.compile(
    r"\((?P<ticker>[A-Z][A-Z0-9.\-/]{0,9})\)\s*"           # (TICKER)
    r"\[(?P<atype>[A-Z]{2})\]\s*"                          # [ST] stock, [OP] option, [EF] ETF...
    r"(?P<ttype>P|S\s*\(partial\)|S|E)\s+"                 # Purchase / Sale / Sale (partial) / Exchange
    r"(?P<tdate>\d{2}/\d{2}/\d{4})\s+"                     # transaction date
    r"(?P<ndate>\d{2}/\d{2}/\d{4})\s+"                     # notification date
    r"(?P<amount>\$[\d,]+\s*-\s*\$[\d,]+|(?:Spouse/DC\s+)?Over\s+\$[\d,]+|\$[\d,]+)",
    re.S)


def _amount(s: str) -> tuple[float, float]:
    nums = [float(x.replace(",", "")) for x in re.findall(r"\$([\d,]+)", s)]
    if "over" in s.lower():
        return nums[0], nums[0]
    return (nums[0], nums[-1]) if nums else (float("nan"), float("nan"))


def parse_house_pdf(path: pathlib.Path) -> list[dict]:
    from pypdf import PdfReader
    try:
        text = "\n".join((pg.extract_text() or "") for pg in PdfReader(str(path)).pages)
    except Exception:
        return []
    out = []
    for m in TX.finditer(text):
        lo, hi = _amount(m["amount"])
        t = m["ttype"].replace(" ", "")
        out.append({
            "ticker": m["ticker"].replace("/", "-").replace(".", "-"),   # Yahoo style: BRK.B -> BRK-B
            "asset_type": m["atype"],
            "tx_type": {"P": "buy", "S": "sell", "S(partial)": "sell_partial", "E": "exchange"}.get(t, t),
            "tx_date": pd.to_datetime(m["tdate"], format="%m/%d/%Y", errors="coerce"),
            "notification_date": pd.to_datetime(m["ndate"], format="%m/%d/%Y", errors="coerce"),
            "amount_min": lo, "amount_max": hi,
        })
    return out


def build_house_trades(years, download: bool = True) -> pd.DataFrame:
    idx = house_index(years)
    if download:
        fetch_house_pdfs(idx)
    rows = []
    for r in idx[idx.electronic].itertuples():
        p = RAW / "pdf" / str(r.year) / f"{r.doc_id}.pdf"
        if not p.exists():
            continue
        for t in parse_house_pdf(p):
            rows.append({"chamber": "House", "doc_id": r.doc_id, "member": r.member, "last": r.last,
                         "state": r.state, "district": r.district, "filing_date": r.filing_date, **t})
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["lag_days"] = (df["filing_date"] - df["tx_date"]).dt.days
    # Same member, ticker, date, type and amount reported twice (amendments, duplicate accounts
    # rows) -> keep the first public filing only.
    df = df.sort_values("filing_date").drop_duplicates(
        ["member", "ticker", "tx_type", "tx_date", "amount_min", "doc_id"])
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "house_trades.csv", index=False)
    stats = {"filings": int(len(idx)), "electronic": int(idx.electronic.sum()),
             "parsed_transactions": int(len(df))}
    (OUT / "house_coverage.json").write_text(json.dumps(stats, indent=1))
    return df


# --------------------------------------------------------------------------- committees
# Committee -> sectors/industries it plausibly has an information edge in.
# Written BEFORE looking at any returns. Broad committees (Appropriations, Ways & Means,
# Senate Finance, Oversight, Budget, Rules) are left out on purpose: they touch everything.
DEF = {"Military/Government/Technical", "Aerospace"}          # Nasdaq's defense industries
COMMITTEE_SECTORS = {
    "HSAS": ("Armed Services", {"industries": DEF}),
    "SSAS": ("Armed Services", {"industries": DEF}),
    "HLIG": ("Intelligence", {"industries": DEF, "sectors": {"Technology"}}),
    "SLIN": ("Intelligence", {"industries": DEF, "sectors": {"Technology"}}),
    "HSIF": ("Energy and Commerce", {"sectors": {"Health Care", "Energy", "Utilities", "Telecommunications", "Technology"}}),
    "HSBA": ("Financial Services", {"sectors": {"Finance", "Real Estate"}}),
    "SSBK": ("Banking, Housing, and Urban Affairs", {"sectors": {"Finance", "Real Estate"}}),
    "HSAG": ("Agriculture", {"sectors": {"Consumer Staples", "Basic Materials"}}),
    "SSAF": ("Agriculture, Nutrition, and Forestry", {"sectors": {"Consumer Staples", "Basic Materials"}}),
    "HSSY": ("Science, Space, and Technology", {"sectors": {"Technology"}, "industries": DEF}),
    "HSPW": ("Transportation and Infrastructure", {"sectors": {"Industrials"}}),
    "HSII": ("Natural Resources", {"sectors": {"Energy", "Basic Materials", "Utilities"}}),
    "SSEG": ("Energy and Natural Resources", {"sectors": {"Energy", "Basic Materials", "Utilities"}}),
    "HSHM": ("Homeland Security", {"sectors": {"Technology"}, "industries": DEF}),
    "SSHR": ("Health, Education, Labor, and Pensions", {"sectors": {"Health Care"}}),
    "SSCM": ("Commerce, Science, and Transportation", {"sectors": {"Technology", "Telecommunications", "Industrials"}}),
}


def committees() -> pd.DataFrame:
    """Current committee seats: one row per (bioguide, committee). Top-level committees only."""
    S = requests.Session(); S.headers.update(UA)
    mem = S.get(f"{LEG}/committee-membership-current.json", timeout=60).json()
    leg = S.get(f"{LEG}/legislators-current.json", timeout=60).json()
    people = {}
    for p in leg:
        t = p["terms"][-1]
        people[p["id"]["bioguide"]] = {"last": p["name"]["last"], "first": p["name"]["first"],
                                       "state": t["state"], "district": t.get("district"),
                                       "chamber": "House" if t["type"] == "rep" else "Senate",
                                       "party": t.get("party")}
    rows = []
    for cid, members in mem.items():
        if len(cid) != 4:          # subcommittees have longer ids, e.g. HSAS28
            continue
        for m in members:
            b = m.get("bioguide")
            if b in people:
                rows.append({"bioguide": b, "committee_id": cid, "title": m.get("title", ""), **people[b]})
    return pd.DataFrame(rows)


def attach_committees(trades: pd.DataFrame, seats: pd.DataFrame) -> pd.DataFrame:
    """Match House filers to committee seats by state + district (robust to name spelling)."""
    h = seats[seats.chamber == "House"].copy()
    h["district"] = pd.to_numeric(h["district"], errors="coerce")
    agg = h.groupby(["state", "district"]).agg(
        committees=("committee_id", lambda s: ",".join(sorted(set(s)))),
        party=("party", "first"), cur_last=("last", "first")).reset_index()
    out = trades.merge(agg, on=["state", "district"], how="left")
    # A different person may now hold the seat: only trust the match if last names agree.
    same = out["cur_last"].fillna("").str.lower().str.split().str[-1] == out["last"].fillna("").str.lower().str.split().str[-1]
    out.loc[~same, ["committees", "party"]] = None
    return out.drop(columns="cur_last")


def committee_related(committee_ids: str | None, sector: str | None, industry: str | None) -> str:
    """Names of the member's committees that cover this stock's sector/industry ('' if none)."""
    if not committee_ids or not isinstance(committee_ids, str):
        return ""
    hits = []
    for cid in committee_ids.split(","):
        if cid in COMMITTEE_SECTORS:
            name, cover = COMMITTEE_SECTORS[cid]
            if sector in cover.get("sectors", set()) or industry in cover.get("industries", set()):
                hits.append(name)
    return "; ".join(sorted(set(hits)))


# --------------------------------------------------------------------------- sectors (Nasdaq)
def sector_info() -> pd.DataFrame:
    """Sector / industry / market cap for every CURRENTLY listed US stock (Nasdaq screener).

    Current listings only: delisted companies have no sector here. Good enough for
    recent trades; a known gap for history.
    """
    path = OUT / "nasdaq_screener.json"
    if not path.exists() or time.time() - path.stat().st_mtime > 7 * 86400:
        r = requests.get("https://api.nasdaq.com/api/screener/stocks",
                         params={"tableonly": "true", "download": "true"},
                         headers={**UA, "Accept": "application/json"}, timeout=60)
        r.raise_for_status()
        OUT.mkdir(parents=True, exist_ok=True)
        path.write_text(r.text)
    rows = json.loads(path.read_text())["data"]["rows"]
    df = pd.DataFrame(rows).rename(columns={"symbol": "ticker", "marketCap": "market_cap"})
    df["ticker"] = df["ticker"].str.replace("/", "-").str.replace("^", "-P", regex=False)
    df["market_cap"] = pd.to_numeric(df["market_cap"], errors="coerce")
    return df[["ticker", "name", "sector", "industry", "market_cap"]]


if __name__ == "__main__":
    years = [int(y) for y in sys.argv[1:]] or [pd.Timestamp.today().year]
    df = build_house_trades(years)
    print(df.groupby(["asset_type", "tx_type"]).size().to_string())
    print("transactions:", len(df), "| median disclosure lag (days):", df["lag_days"].median())
