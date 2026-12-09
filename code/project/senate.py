"""
Senate stock trades from the OFFICIAL eFD system (efdsearch.senate.gov), STOCK Act
Periodic Transaction Reports, in the same format as congress.py's House data.

CONSENT: the site requires accepting the statement of 5 U.S.C. app. § 105(c) (no use
for any unlawful or commercial purpose other than news media, credit ratings, or
soliciting money). The project owner accepted it for personal research on 2026-12-09
(journal/rules.md, "Data-use consents"); this code accepts it on the owner's behalf for
this project only.

Paper (scanned) reports are skipped: they are images, not text.

Run:  python code/project/senate.py        (2019 -> today; cached, polite)
Educational only. Not investment advice.
"""
from __future__ import annotations

import html
import pathlib
import re
import time

import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "senate"
OUT = ROOT / "data" / "congress"
BASE = "https://efdsearch.senate.gov"
UA = {"User-Agent": "Mozilla/5.0 (personal research script)"}


def session(tries: int = 5) -> requests.Session:
    """New session with the agreement accepted. Backs off if the site is throttling us."""
    for k in range(tries):
        try:
            S = requests.Session(); S.headers.update(UA)
            r = S.get(f"{BASE}/search/home/", timeout=30)
            m = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', r.text)
            if r.status_code == 200 and m:
                S.post(f"{BASE}/search/home/", data={"prohibition_agreement": "1", "csrfmiddlewaretoken": m.group(1)},
                       headers={"Referer": f"{BASE}/search/home/"}, timeout=30)
                return S
            print(f"  session: HTTP {r.status_code}, waiting {60*(k+1)}s", flush=True)
        except requests.RequestException as e:
            print(f"  session: {type(e).__name__}, waiting {60*(k+1)}s", flush=True)
        time.sleep(60 * (k + 1))
    raise RuntimeError("Senate eFD unavailable after retries")


def list_ptrs(S: requests.Session, start: str = "01/01/2019") -> pd.DataFrame:
    rows, offset = [], 0
    while True:
        csrf = S.cookies.get("csrftoken")
        data = {"start": str(offset), "length": "100", "report_types": "[11]", "filer_types": "[]",
                "submitted_start_date": f"{start} 00:00:00", "submitted_end_date": "", "candidate_state": "",
                "senator_state": "", "office_id": "", "first_name": "", "last_name": "", "csrfmiddlewaretoken": csrf}
        for k in range(5):                           # the site's bot protection sometimes answers with HTML
            try:
                j = S.post(f"{BASE}/search/report/data/", data=data, timeout=60,
                           headers={"Referer": f"{BASE}/search/", "X-CSRFToken": csrf}).json()
                break
            except (requests.RequestException, ValueError) as e:
                print(f"  list page {offset}: {type(e).__name__}, retry in {30*(k+1)}s", flush=True)
                time.sleep(30 * (k + 1)); S = session(); csrf = S.cookies.get("csrftoken")
                data["csrfmiddlewaretoken"] = csrf
        else:
            raise RuntimeError(f"could not list Senate reports at offset {offset}")
        for first, last, office, link, date in j.get("data", []):
            m = re.search(r'/search/view/(ptr|paper)/([0-9a-f\-]+)/', link)
            rows.append({"first": first.strip(), "last": last.strip(), "office": office,
                         "kind": m.group(1) if m else None, "doc_id": m.group(2) if m else None,
                         "filing_date": pd.to_datetime(date, format="%m/%d/%Y", errors="coerce")})
        offset += 100
        if offset >= j.get("recordsTotal", 0):
            break
        time.sleep(0.5)
    df = pd.DataFrame(rows)
    df["member"] = (df["first"] + " " + df["last"]).str.strip()
    return df


def fetch_ptr(S, doc_id: str) -> str | None:
    p = RAW / f"{doc_id}.html"
    if p.exists() and p.stat().st_size > 1000:
        return p.read_text()
    try:
        r = S.get(f"{BASE}/search/view/ptr/{doc_id}/", timeout=60)
    except requests.RequestException as e:
        print(f"  {doc_id}: {type(e).__name__}", flush=True); return None
    if r.status_code != 200 or "<table" not in r.text:
        print(f"  {doc_id}: HTTP {r.status_code}, {len(r.text)} bytes", flush=True); return None
    RAW.mkdir(parents=True, exist_ok=True)
    p.write_text(r.text)
    return r.text


def _cells(row: str) -> list[str]:
    return [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
            for c in re.findall(r"(?is)<t[hd][^>]*>(.*?)</t[hd]>", row)]


def parse_ptr(text: str) -> list[dict]:
    t = re.search(r"(?is)<table.*?</table>", text)
    if not t:
        return []
    rows = re.findall(r"(?is)<tr.*?</tr>", t.group(0))
    if not rows:
        return []
    head = [h.lower() for h in _cells(rows[0])]
    out = []
    for row in rows[1:]:
        c = dict(zip(head, _cells(row)))
        amt = [float(x.replace(",", "")) for x in re.findall(r"\$([\d,]+)", c.get("amount", ""))]
        typ = c.get("type", "").lower()
        out.append({
            "tx_date": pd.to_datetime(c.get("transaction date"), format="%m/%d/%Y", errors="coerce"),
            "owner": c.get("owner"),
            "ticker": (c.get("ticker") or "").strip().upper().replace(".", "-"),
            "asset_name": c.get("asset name"),
            "asset_type": "ST" if c.get("asset type", "").lower() == "stock" else c.get("asset type", ""),
            "tx_type": "buy" if typ.startswith("purchase") else "sell_partial" if "partial" in typ
                       else "sell" if typ.startswith("sale") else "exchange" if "exchange" in typ else typ,
            "amount_min": amt[0] if amt else float("nan"),
            "amount_max": amt[-1] if amt else float("nan"),
        })
    return out


def build_senate_trades(start: str = "01/01/2019", delay: float = 1.0) -> pd.DataFrame:
    S = session()
    idx = list_ptrs(S, start)
    idx.to_csv(OUT / "senate_index.csv", index=False)
    rows, fetched, failed = [], 0, []
    for i, r in enumerate(idx[idx.kind == "ptr"].itertuples()):
        cached = (RAW / f"{r.doc_id}.html").exists()
        text = fetch_ptr(S, r.doc_id)
        if text is None and not cached:              # session expired or throttled: wait, renew, retry once
            time.sleep(30); S = session(); text = fetch_ptr(S, r.doc_id)
            if text is None:
                failed.append(r.doc_id)
        if not cached:
            fetched += 1; time.sleep(delay)
            if fetched % 100 == 0:
                print(f"  fetched {fetched} reports ({i+1}/{(idx.kind=='ptr').sum()})", flush=True)
        for t in parse_ptr(text or ""):
            rows.append({"chamber": "Senate", "doc_id": r.doc_id, "member": r.member, "last": r.last,
                         "state": None, "district": None, "filing_date": r.filing_date, **t})
    df = pd.DataFrame(rows)
    df = df[df.ticker.str.fullmatch(r"[A-Z][A-Z0-9\-]{0,6}")]           # '--' = no ticker
    df["lag_days"] = (df["filing_date"] - df["tx_date"]).dt.days
    df.to_csv(OUT / "senate_trades.csv", index=False)
    pd.Series(failed, name="doc_id").to_csv(OUT / "senate_failed.csv", index=False)
    print(f"Senate: {len(failed)} electronic reports could not be fetched (listed in senate_failed.csv)")
    print(f"Senate: {len(idx)} reports ({(idx.kind=='paper').sum()} paper, skipped), {len(df)} ticker transactions")
    return df


if __name__ == "__main__":
    df = build_senate_trades()
    print(df.groupby(["asset_type", "tx_type"]).size().to_string())
    print("median disclosure lag (days):", df["lag_days"].median())
