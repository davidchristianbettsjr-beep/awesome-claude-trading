"""
SEC insider-transaction data (Forms 3/4/5) for S6. Spec: strategies/mine/S6-insider-clusters.md.
Round 2 plan (committed before any download): research/2026-12-18-round2-plan.md.

  python3 -I code/project/insider.py download   quarterly ZIPs 2013 Q1..newest -> data/insider/ (round 2)
  python3 -I code/project/insider.py download 2006q1 2012q4 --keep-tickers
                     round 4: the earlier quarters, keeping round 2's company_tickers.json
  purchases()        qualifying Form 4 purchases, one row per transaction x qualifying owner
  symbols()          trading symbols each issuer used in its Form 4 filings, with first/last use
  company_tickers()  SEC's current CIK -> ticker list
  filings_8k(ciks)   each company's 8-K filings (date, event date, items) from SEC's filing index,
                     for round 4's earnings dates (Item 2.02)

purchases(), symbols() and counts() read only the quarters from `first` to `last`. The defaults
(2013 Q1 onward) are round 2's, so round 2 reproduces exactly when earlier quarters are on disk too.

SEC asks automated clients to declare a contact in the User-Agent header. This script never
holds that contact itself: it reads it at run time from the SEC_CONTACT environment variable,
or from the file ~/.sec_contact (outside the repo), holding the address the owner chose. It is never printed
or saved in the repo.

Downloaded ZIPs are untrusted data: they are parsed as plain tab-separated text, nothing in
them is executed, and they live in data/insider/raw (git-ignored).

Educational only. Not investment advice.
"""
from __future__ import annotations

import csv
import io
import json
import os
import pathlib
import re
import sys
import time
import zipfile

import numpy as np
import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
DIR = ROOT / "data" / "insider"
RAW = DIR / "raw"
PAGE = "https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets"
TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
SUBMISSIONS_URL = "https://data.sec.gov/submissions/"
FIRST = "2013q1"
SUB_PAUSE = 0.2                  # seconds between filing-index requests (5 a second)
PAUSE = 1.0                      # seconds between SEC requests (SEC allows up to 10 a second)

# spec: "the security title doesn't contain ..." (common stock and ADSs count)
BAD_TITLE = re.compile(r"\b(?:prefer\w*|notes?|debentures?|warrants?|rights?|units?|bonds?)\b", re.I)  # whole words
SYMBOL_OK = re.compile(r"^[A-Z]{1,5}(-[A-Z]{1,2})?$")
NOT_SYMBOLS = {"NONE", "NA", "N-A", "NULL", "TBD", "TBA", "NOT"}      # placeholders filers type


# ---------------------------------------------------------------- SEC access

def _contact() -> str:
    c = os.environ.get("SEC_CONTACT", "").strip()
    f = pathlib.Path.home() / ".sec_contact"
    if not c and f.exists():
        c = f.read_text().strip()
    if "@" not in c:
        raise SystemExit("No SEC contact set: export SEC_CONTACT=... or put the address the owner chose "
                         "in ~/.sec_contact (outside the repo)")
    return c


def _session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": f"Personal research {_contact()}", "Accept-Encoding": "gzip, deflate"})
    return s


def _get(s: requests.Session, url: str, tries: int = 4, pause: float = PAUSE) -> requests.Response:
    for k in range(tries):
        r = s.get(url, timeout=120)
        if r.status_code == 200:
            time.sleep(pause)
            return r
        if r.status_code in (403, 429, 503):
            wait = 30 * (k + 1)
            print(f"  [sec] HTTP {r.status_code} for {url.rsplit('/', 1)[-1]}; waiting {wait}s", flush=True)
            time.sleep(wait)
            continue
        r.raise_for_status()
    raise SystemExit(f"SEC refused {url} {tries} times; stopping (fair-access limits)")


def quarter_links(s: requests.Session) -> dict[str, str]:
    """{'2013q1': url, ...} from the SEC data-set page."""
    html = _get(s, PAGE).text
    links = {}
    for href in re.findall(r'href="([^"]*?(\d{4}q[1-4])_form345\.zip)"', html):
        url, q = href
        links[q] = url if url.startswith("http") else "https://www.sec.gov" + url
    return dict(sorted(links.items()))


# ---------------------------------------------------------------- parsing (one quarter)

def _tsv(z: zipfile.ZipFile, name: str, cols: list[str]) -> pd.DataFrame:
    member = next((m for m in z.namelist() if m.upper().endswith(name.upper())), None)
    if member is None:
        raise ValueError(f"{name} missing from the ZIP")
    with z.open(member) as fh:
        df = pd.read_csv(io.TextIOWrapper(fh, encoding="utf-8", errors="replace"), sep="\t", dtype=str,
                         quoting=csv.QUOTE_NONE, keep_default_na=False, usecols=lambda c: c in cols)
    missing = set(cols) - set(df.columns)
    if missing:
        raise ValueError(f"{name}: columns {sorted(missing)} not found")
    return df


def _date(s: pd.Series) -> pd.Series:
    d = pd.to_datetime(s, format="%d-%b-%Y", errors="coerce")
    alt = pd.to_datetime(s[d.isna()], errors="coerce")           # in case a quarter uses another format
    d[d.isna()] = alt
    return d


def clean_symbol(x: str) -> str:
    t = str(x).upper().strip()
    t = re.sub(r"^(NYSE|NASDAQ|NYSEAMERICAN|NYSE AMERICAN|AMEX|OTC|OTCQB|OTCQX)\s*[:\-]?\s*", "", t)
    t = t.split()[0] if t.split() else ""
    t = t.replace(".", "-").replace("/", "-")
    return t if SYMBOL_OK.match(t) and t not in NOT_SYMBOLS else ""


def parse_quarter(path: pathlib.Path) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    with zipfile.ZipFile(path) as z:
        sub = _tsv(z, "SUBMISSION.tsv", ["ACCESSION_NUMBER", "FILING_DATE", "DOCUMENT_TYPE", "ISSUERCIK",
                                         "ISSUERNAME", "ISSUERTRADINGSYMBOL"])
        own = _tsv(z, "REPORTINGOWNER.tsv", ["ACCESSION_NUMBER", "RPTOWNERCIK", "RPTOWNERNAME",
                                             "RPTOWNER_RELATIONSHIP", "RPTOWNER_TITLE"])
        tr = _tsv(z, "NONDERIV_TRANS.tsv", ["ACCESSION_NUMBER", "NONDERIV_TRANS_SK", "SECURITY_TITLE",
                                            "TRANS_DATE", "TRANS_CODE", "TRANS_SHARES", "TRANS_PRICEPERSHARE",
                                            "TRANS_ACQUIRED_DISP_CD"])
    n = {"submissions": len(sub)}
    sub = sub[sub.DOCUMENT_TYPE.str.strip() == "4"].copy()          # original Form 4 only
    n["form4"] = len(sub)
    sub["filing_date"] = _date(sub.FILING_DATE)
    n["form4_bad_date"] = int(sub.filing_date.isna().sum())

    sym = sub.assign(symbol=sub.ISSUERTRADINGSYMBOL.map(clean_symbol))
    sym = sym[sym.symbol != ""].groupby(["ISSUERCIK", "symbol"], as_index=False).agg(
        first=("filing_date", "min"), last=("filing_date", "max"))

    tr = tr[(tr.TRANS_CODE.str.strip() == "P") & (tr.TRANS_ACQUIRED_DISP_CD.str.strip() == "A")].copy()
    n["code_P_acquired"] = len(tr)
    tr["shares"] = pd.to_numeric(tr.TRANS_SHARES, errors="coerce")
    tr["price"] = pd.to_numeric(tr.TRANS_PRICEPERSHARE, errors="coerce")
    tr["trans_date"] = _date(tr.TRANS_DATE)
    tr = tr[(tr.shares > 0) & (tr.price > 0) & tr.trans_date.notna()]
    tr = tr[~tr.SECURITY_TITLE.str.contains(BAD_TITLE)]
    n["P_valid_common"] = len(tr)

    rel = own.RPTOWNER_RELATIONSHIP.str.lower()
    own = own[rel.str.contains("director") | rel.str.contains("officer")]

    df = (tr.merge(sub[["ACCESSION_NUMBER", "filing_date", "ISSUERCIK", "ISSUERNAME", "ISSUERTRADINGSYMBOL"]],
                   on="ACCESSION_NUMBER")
            .merge(own, on="ACCESSION_NUMBER"))
    n["qualifying_rows"] = len(df)
    df = df.rename(columns={"ACCESSION_NUMBER": "accession", "NONDERIV_TRANS_SK": "trans_sk",
                            "ISSUERCIK": "cik", "ISSUERNAME": "issuer", "ISSUERTRADINGSYMBOL": "symbol_raw",
                            "RPTOWNERCIK": "owner_cik", "RPTOWNERNAME": "owner", "RPTOWNER_RELATIONSHIP": "relationship",
                            "RPTOWNER_TITLE": "title", "SECURITY_TITLE": "security"})
    keep = ["accession", "trans_sk", "filing_date", "trans_date", "cik", "issuer", "symbol_raw", "owner_cik",
            "owner", "relationship", "title", "security", "shares", "price"]
    return df[keep], sym, n


# ---------------------------------------------------------------- download + cache

def in_range(q: str, first: str = FIRST, last: str | None = None) -> bool:
    return q >= first and (last is None or q <= last)


def _quarter(path: pathlib.Path) -> str:
    return path.name.split("_")[1].split(".")[0]


def download(first: str = FIRST, last: str | None = None, tickers: bool = True) -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    s = _session()
    links = {q: u for q, u in quarter_links(s).items() if in_range(q, first, last)}
    if not links:
        raise SystemExit("No quarterly ZIP links found on the SEC page: the page layout may have changed")
    print(f"{len(links)} quarters available: {min(links)}..{max(links)}", flush=True)
    counts = {}
    cpath = DIR / "counts.json"
    if cpath.exists():
        counts = json.loads(cpath.read_text())
    for q, url in links.items():
        out_p, out_s = DIR / f"purchases_{q}.csv.gz", DIR / f"symbols_{q}.csv.gz"
        if out_p.exists() and out_s.exists() and q in counts:
            continue
        zp = RAW / f"{q}_form345.zip"
        if not zp.exists():
            r = _get(s, url)
            zp.write_bytes(r.content)
        df, sym, n = parse_quarter(zp)
        df.to_csv(out_p, index=False)
        sym.to_csv(out_s, index=False)
        counts[q] = n
        cpath.write_text(json.dumps(counts, indent=1))
        zp.unlink()                                       # keep only the compact extract
        print(f"  {q}: {n}", flush=True)
    if not tickers:
        return
    tk = _get(s, TICKERS_URL).json()
    (DIR / "company_tickers.json").write_text(json.dumps(tk))
    print(f"company_tickers.json: {len(tk):,} rows", flush=True)


def purchases(first: str = FIRST, last: str | None = None) -> pd.DataFrame:
    files = sorted(f for f in DIR.glob("purchases_*.csv.gz") if in_range(_quarter(f), first, last))
    if not files:
        raise SystemExit("No insider data yet: run `python3 -I code/project/insider.py download` first")
    df = pd.concat([pd.read_csv(f, dtype={"cik": str, "owner_cik": str, "accession": str, "trans_sk": str})
                    for f in files], ignore_index=True)
    for c in ("filing_date", "trans_date"):                    # a few filings have impossible years (e.g. 0013)
        df[c] = pd.to_datetime(df[c], format="%Y-%m-%d", errors="coerce")
    df = df[df.filing_date.notna() & df.trans_date.notna() & (df.trans_date.dt.year >= 1990)]
    df["cik"] = df.cik.str.lstrip("0")
    df["owner_cik"] = df.owner_cik.str.lstrip("0")
    return df.drop_duplicates(["accession", "trans_sk", "owner_cik"])


def symbols(first: str = FIRST, last: str | None = None) -> pd.DataFrame:
    df = pd.concat([pd.read_csv(f, dtype={"ISSUERCIK": str}, parse_dates=["first", "last"])
                    for f in sorted(DIR.glob("symbols_*.csv.gz")) if in_range(_quarter(f), first, last)],
                   ignore_index=True)
    df["cik"] = df.ISSUERCIK.str.lstrip("0")
    return df.groupby(["cik", "symbol"], as_index=False).agg(first=("first", "min"), last=("last", "max"))


def company_tickers() -> pd.DataFrame:
    """Current CIK -> ticker rows, in SEC's order (Yahoo-style tickers: '.' and '/' become '-')."""
    tk = json.loads((DIR / "company_tickers.json").read_text())
    df = pd.DataFrame([tk[k] for k in sorted(tk, key=int)])
    df["cik"] = df.cik_str.astype(str)
    df["ticker"] = df.ticker.astype(str).str.upper().str.replace(r"[./]", "-", regex=True)
    df["order"] = range(len(df))
    return df[["cik", "ticker", "title", "order"]]


def counts(first: str = FIRST, last: str | None = None) -> dict:
    return {q: n for q, n in json.loads((DIR / "counts.json").read_text()).items() if in_range(q, first, last)}


# ---------------------------------------------------------------- 8-K filings (round 4: earnings dates)

SUB_COLS = ["accessionNumber", "filingDate", "reportDate", "form", "items"]


def parse_submissions(block: dict) -> pd.DataFrame:
    """One page of SEC's filing index (the 'recent' block, or an older-filings file) -> one row per filing."""
    cols = {c: block.get(c, []) for c in SUB_COLS}
    n = len(cols["accessionNumber"])
    if any(len(v) != n for v in cols.values()):
        raise ValueError("filing index: columns of different lengths")
    df = pd.DataFrame(cols)
    for c in ("filingDate", "reportDate"):
        df[c] = pd.to_datetime(df[c], format="%Y-%m-%d", errors="coerce")          # "" -> NaT
    df["items"] = df["items"].fillna("").astype(str)
    return df


def filings_8k(ciks, start: str = "2005-01-01", end: str = "2013-12-31", pause: float = SUB_PAUSE) -> pd.DataFrame:
    """8-K filings (form, filing date, event date, items) for each CIK, from data.sec.gov/submissions.
    Cached in data/insider/filings_8k.csv.gz; CIKs already fetched (even with no 8-Ks) aren't requested again.
    The JSON is untrusted data: only these fields are read, and nothing in it is executed."""
    path, done_path = DIR / "filings_8k.csv.gz", DIR / "filings_8k_ciks.json"
    have = pd.read_csv(path, dtype={"cik": str, "accessionNumber": str, "form": str, "items": str},
                       parse_dates=["filingDate", "reportDate"],
                       keep_default_na=False, na_values={"filingDate": [""], "reportDate": [""]}) \
        if path.exists() else pd.DataFrame(columns=["cik"] + SUB_COLS)
    done = set(json.loads(done_path.read_text())) if done_path.exists() else set()
    todo = sorted({str(int(c)) for c in ciks} - done)
    if not todo:
        return have
    s = _session()
    lo, hi = pd.Timestamp(start), pd.Timestamp(end)
    rows = []

    def save(k):
        nonlocal have, rows
        have = pd.concat([have] + rows, ignore_index=True).drop_duplicates(["cik", "accessionNumber"])
        rows = []
        have.to_csv(path, index=False)
        done_path.write_text(json.dumps(sorted(done)))
        print(f"  8-K filing index: {k}/{len(todo)} companies", flush=True)

    k = 0
    try:
        for k, c in enumerate(todo, 1):
            try:
                j = _get(s, f"{SUBMISSIONS_URL}CIK{int(c):010d}.json", pause=pause).json()
            except requests.HTTPError as exc:                   # 404: SEC has no filing index for this CIK
                if exc.response is None or exc.response.status_code != 404:
                    raise
                done.add(c)
                continue
            pages = [parse_submissions(j.get("filings", {}).get("recent", {}))]
            for f in j.get("filings", {}).get("files", []):
                if pd.Timestamp(f.get("filingTo", "2100-01-01")) < lo or pd.Timestamp(f.get("filingFrom", "1900-01-01")) > hi:
                    continue                                     # an older-filings page outside the window
                name = str(f.get("name", ""))
                if not re.fullmatch(r"CIK\d{10}-submissions-\d{3}\.json", name):
                    raise ValueError(f"unexpected filing-index page name {name!r}")
                pages.append(parse_submissions(_get(s, SUBMISSIONS_URL + name, pause=pause).json()))
            df = pd.concat(pages, ignore_index=True)
            rows.append(df[df.form.isin(["8-K", "8-K/A"]) & df.filingDate.between(lo, hi)].assign(cik=c))
            done.add(c)
            if k % 200 == 0:
                save(k)
    finally:                                                     # keep what was fetched, even after a refusal
        save(k)
    return have


def results_dates(f8k: pd.DataFrame) -> dict:
    """{cik: sorted datetime64[D] array} of earnings report dates: original 8-Ks listing Item 2.02
    (results of operations); both the event date and the filing date count."""
    f = f8k[(f8k.form == "8-K") & f8k["items"].astype(str).map(lambda x: "2.02" in re.findall(r"\d+\.\d+", x))]
    out = {}
    for c, g in f.groupby("cik"):
        d = pd.concat([g.filingDate, g.reportDate]).dropna().to_numpy("datetime64[D]")
        out[str(c)] = np.unique(d)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["download"]:
        qs = [x for x in a[1:] if re.fullmatch(r"\d{4}q[1-4]", x)]
        download(qs[0] if qs else FIRST, qs[1] if len(qs) > 1 else None, tickers="--keep-tickers" not in a)
    else:
        print(__doc__)
