"""
reports/dashboard.html for the S5 practice paper run: one static, self-contained page.

Built by paper.py every evening from the same numbers as journal/trades.csv and journal/paper/.
Charts are inline SVG (readable with JavaScript off); a small script adds hover readouts.
Design follows the dataviz method:
  - hero number = the sleeve's P/L; KPI tiles for the rest (one strategy -> no one-bar chart)
  - equity chart: emphasis form (S5 in blue, the SPY control in context gray), one $ axis
  - P/L by ETF: diverging bars around $0 (blue gain / red loss, validated in both modes)
  - win rate: one line plus a dashed reference line at the backtest's win rate
  - every chart has a table view; light and dark themes are both selected

Educational only. Not investment advice.
"""
from __future__ import annotations

import html
import json
import math
import pathlib

import pandas as pd

BACKTEST_WIN_RATE = 60.87       # S5 V1, test period 2014-2026 (backtests/S5-etf-pullback/2026-12-16)
W, H = 720, 260
ML, MR, MT, MB = 64, 132, 16, 36

CSS = """
.viz-root{color-scheme:light;--page:#f9f9f9;--surface-1:#ffffff;--text-primary:#191919;--text-secondary:#666666;
--grid:#e7e7e7;--axis:#c2c2c2;--border:rgba(11,11,11,.10);--accent:#257de0;--context:#666666;--gain:#257de0;
--loss:#ec4647;--good-text:#006c10;--bad-text:#b42318}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;--page:#0b0b0b;
--surface-1:#191919;--text-primary:#efefef;--text-secondary:#9c9c9c;--grid:#303030;--axis:#474747;
--border:rgba(255,255,255,.10);--accent:#338ced;--context:#9c9c9c;--gain:#338ced;--loss:#eb6263;--good-text:#53c556;
--bad-text:#ff8a80}}
:root[data-theme="dark"] .viz-root{color-scheme:dark;--page:#0b0b0b;--surface-1:#191919;--text-primary:#efefef;
--text-secondary:#9c9c9c;--grid:#303030;--axis:#474747;--border:rgba(255,255,255,.10);--accent:#338ced;
--context:#9c9c9c;--gain:#338ced;--loss:#eb6263;--good-text:#53c556;--bad-text:#ff8a80}
*{box-sizing:border-box}
body{margin:0}
.viz-root{background:var(--page);color:var(--text-primary);font-family:system-ui,-apple-system,"Segoe UI",sans-serif;
min-height:100vh;padding:24px}
.wrap{max-width:1040px;margin:0 auto}
h1{font-size:22px;font-weight:600;margin:0 0 4px}
h2{font-size:15px;font-weight:600;margin:0 0 2px}
.sub{color:var(--text-secondary);font-size:13px;margin:0 0 4px;line-height:1.45}
.card{background:var(--surface-1);border:1px solid var(--border);border-radius:12px;padding:18px 20px;margin:16px 0;
position:relative}
.hero{display:grid;grid-template-columns:minmax(230px,auto) 1fr;gap:28px;align-items:center}
@media (max-width:700px){.hero{grid-template-columns:1fr}}
.hero .big{font-size:52px;font-weight:600;line-height:1}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
.tile{border:1px solid var(--border);border-radius:10px;padding:10px 12px}
.tile .l{font-size:12px;color:var(--text-secondary)}
.tile .v{font-size:22px;font-weight:600;margin-top:2px}
.tile .d{font-size:12px;color:var(--text-secondary);margin-top:2px}
svg{display:block;width:100%;height:auto;overflow:visible}
svg text{font-family:inherit;fill:var(--text-secondary);font-size:12px;font-variant-numeric:tabular-nums}
svg .lab{fill:var(--text-primary);font-size:12px;font-weight:600}
.legend{display:flex;gap:18px;font-size:12px;color:var(--text-secondary);margin:8px 0 4px}
.legend span{display:inline-flex;align-items:center;gap:6px}
.key{display:inline-block;width:16px;height:2px;border-radius:1px}
.swatch{display:inline-block;width:10px;height:10px;border-radius:2px}
table{border-collapse:collapse;width:100%;font-size:13px;font-variant-numeric:tabular-nums}
th,td{text-align:right;padding:6px 8px;border-bottom:1px solid var(--grid);white-space:nowrap}
th{color:var(--text-secondary);font-weight:500}
th:first-child,td:first-child,th.l,td.l{text-align:left}
details{margin-top:8px;font-size:13px}
summary{cursor:pointer;color:var(--text-secondary)}
.tablewrap{overflow-x:auto}
.empty{color:var(--text-secondary);font-size:13px;padding:24px 0}
.tip{position:absolute;pointer-events:none;background:var(--surface-1);border:1px solid var(--border);border-radius:8px;
padding:8px 10px;font-size:12px;box-shadow:0 4px 16px rgba(0,0,0,.12);display:none;min-width:150px;z-index:2}
.tip .t{color:var(--text-secondary);margin-bottom:4px}
.tip .r{display:flex;align-items:center;gap:8px;margin-top:2px}
.tip .r b{font-weight:600;color:var(--text-primary)}
.tip .r i{font-style:normal;color:var(--text-secondary)}
.hit{fill:transparent}
.bar:hover,.bar:focus{opacity:.8;outline:none}
.note{font-size:12px;color:var(--text-secondary);margin-top:10px;line-height:1.5}
.up{color:var(--good-text)} .down{color:var(--bad-text)}
"""

JS = r"""
(function(){
  function fmt(v){var s=v<0?'-':(v>0?'+':'');return s+'$'+Math.abs(v).toFixed(2);}
  function row(tip,color,value,label,dash){
    var r=document.createElement('div');r.className='r';
    var k=document.createElement('span');k.className='key';k.style.background=color;
    if(dash){k.style.background='none';k.style.borderTop='2px dashed '+color;k.style.height='0';}
    var b=document.createElement('b');b.textContent=value;
    var i=document.createElement('i');i.textContent=label;
    r.appendChild(k);r.appendChild(b);r.appendChild(i);tip.appendChild(r);
  }
  function place(tip,card,x,y){
    var cw=card.clientWidth;tip.style.display='block';
    var left=x+14;if(left+tip.offsetWidth>cw-8){left=x-tip.offsetWidth-14;}
    tip.style.left=Math.max(8,left)+'px';tip.style.top=Math.max(8,y-10)+'px';
  }
  document.querySelectorAll('[data-line]').forEach(function(card){
    var d=JSON.parse(card.querySelector('script[type="application/json"]').textContent);
    var svg=card.querySelector('svg'),hit=svg.querySelector('.hit'),cross=svg.querySelector('.cross');
    var tip=card.querySelector('.tip');
    function show(evt){
      var pt=svg.createSVGPoint();pt.x=evt.clientX;pt.y=evt.clientY;
      var p=pt.matrixTransform(svg.getScreenCTM().inverse());
      var best=0,bd=1e9;d.x.forEach(function(x,k){var dd=Math.abs(x-p.x);if(dd<bd){bd=dd;best=k;}});
      cross.setAttribute('x1',d.x[best]);cross.setAttribute('x2',d.x[best]);cross.style.display='block';
      tip.textContent='';var t=document.createElement('div');t.className='t';t.textContent=d.labels[best];tip.appendChild(t);
      d.series.forEach(function(s){var v=s.values[best];if(v===null)return;
        var c=getComputedStyle(card).getPropertyValue(s.color);
        row(tip,c,s.pct?(v.toFixed(0)+'%'):fmt(v),s.name,false);});
      if(d.ref){row(tip,getComputedStyle(card).getPropertyValue('--text-secondary'),d.ref.value,d.ref.name,true);}
      var r=card.getBoundingClientRect();place(tip,card,evt.clientX-r.left,evt.clientY-r.top);
    }
    function hide(){tip.style.display='none';cross.style.display='none';}
    hit.addEventListener('pointermove',show);hit.addEventListener('pointerleave',hide);
  });
  document.querySelectorAll('[data-bars]').forEach(function(card){
    var tip=card.querySelector('.tip');
    card.querySelectorAll('.bar').forEach(function(b){
      function show(evt){
        tip.textContent='';var t=document.createElement('div');t.className='t';t.textContent=b.dataset.name;tip.appendChild(t);
        var c=getComputedStyle(card).getPropertyValue(b.dataset.color);
        row(tip,c,fmt(parseFloat(b.dataset.value)),b.dataset.detail,false);
        var r=card.getBoundingClientRect(),bb=b.getBoundingClientRect();
        place(tip,card,(evt&&evt.clientX?evt.clientX:bb.right)-r.left,bb.top-r.top);
      }
      b.addEventListener('pointermove',show);b.addEventListener('focus',show);
      b.addEventListener('pointerleave',function(){tip.style.display='none';});
      b.addEventListener('blur',function(){tip.style.display='none';});
    });
  });
})();
"""


def esc(x) -> str:
    return html.escape(str(x))


def money(x: float) -> str:
    return f"{'+' if x > 0 else '-' if x < 0 else ''}${abs(x):,.2f}"


def nice_ticks(lo: float, hi: float, n: int = 5) -> list[float]:
    lo, hi = min(lo, 0.0), max(hi, 0.0)
    if hi - lo < 1e-9:
        hi = lo + 1.0
    raw = (hi - lo) / max(n - 1, 1)
    mag = 10 ** math.floor(math.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    a, b = math.floor(lo / step) * step, math.ceil(hi / step) * step
    k = int(round((b - a) / step))
    return [a + i * step for i in range(k + 1)]


def tick_label(v: float, dollars: bool) -> str:
    if not dollars:
        return f"{v:.0f}%"
    s = "-" if v < 0 else ""
    return f"{s}${abs(v):,.0f}" if abs(v) >= 10 or v == int(v) else f"{s}${abs(v):,.2f}"


def line_chart(cid, labels, series, dollars=True, yrange=None, ref=None, xlabels=None) -> str:
    """series: list of dict(name, values, color (CSS var), emphasis). One y axis only."""
    n = len(labels)
    allv = [v for s in series for v in s["values"] if v is not None]
    if ref:
        allv.append(ref["y"])
    ticks = nice_ticks(min(allv), max(allv)) if yrange is None else yrange
    y0, y1 = ticks[0], ticks[-1]
    pw, ph = W - ML - MR, H - MT - MB

    def X(i):
        return ML + (pw * i / (n - 1) if n > 1 else pw / 2)

    def Y(v):
        return MT + ph * (1 - (v - y0) / (y1 - y0))
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="{cid}-t">']
    for t in ticks:
        cls = "var(--axis)" if abs(t) < 1e-9 and dollars else "var(--grid)"
        out.append(f'<line x1="{ML}" x2="{W - MR}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="{cls}" stroke-width="1"/>')
        out.append(f'<text x="{ML - 8}" y="{Y(t) + 4:.1f}" text-anchor="end">{esc(tick_label(t, dollars))}</text>')
    xl = xlabels or labels
    idx = sorted({0, n - 1, *[round(k * (n - 1) / 5) for k in range(1, 5)]}) if n > 1 else [0]
    for i in idx:
        out.append(f'<text x="{X(i):.1f}" y="{H - MB + 20}" text-anchor="middle">{esc(xl[i])}</text>')
    if ref:
        out.append(f'<line x1="{ML}" x2="{W - MR}" y1="{Y(ref["y"]):.1f}" y2="{Y(ref["y"]):.1f}" '
                   f'stroke="var(--text-secondary)" stroke-width="1.5" stroke-dasharray="6 4"/>')
        out.append(f'<text x="{W - MR + 8}" y="{Y(ref["y"]) + 4:.1f}">{esc(ref["label"])}</text>')
    ends = []
    for s in sorted(series, key=lambda s: s.get("emphasis", False)):          # emphasis drawn last (on top)
        pts = [(X(i), Y(v)) for i, v in enumerate(s["values"]) if v is not None]
        if len(pts) > 1:
            d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
            out.append(f'<path d="{d}" fill="none" stroke="var({s["color"]})" stroke-width="2" '
                       f'stroke-linejoin="round" stroke-linecap="round"/>')
        if pts:
            x, y = pts[-1]
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="var({s["color"]})" '
                       f'stroke="var(--surface-1)" stroke-width="2"/>')
            last = [v for v in s["values"] if v is not None][-1]
            ends.append([y, s, last, x])
    ends.sort(key=lambda e: e[0])                                             # end labels: keep 16px apart
    for k in range(1, len(ends)):
        if ends[k][0] - ends[k - 1][0] < 16:
            ends[k][0] = ends[k - 1][0] + 16
    for y, s, last, x in ends:
        val = f"{last:.0f}%" if not dollars else money(last)
        out.append(f'<text class="lab" x="{W - MR + 10}" y="{y + 4:.1f}">{esc(val)}</text>')
        out.append(f'<text x="{W - MR + 10}" y="{y + 18:.1f}">{esc(s["short"])}</text>')
    out.append(f'<line class="cross" x1="0" x2="0" y1="{MT}" y2="{H - MB}" stroke="var(--axis)" stroke-width="1" '
               f'style="display:none"/>')
    out.append(f'<rect class="hit" x="{ML}" y="{MT}" width="{pw}" height="{ph}"/>')
    out.append("</svg>")
    data = {"x": [round(X(i), 1) for i in range(n)], "labels": labels,
            "series": [{"name": s["name"], "values": s["values"], "color": s["color"], "pct": not dollars}
                       for s in series]}
    if ref:
        data["ref"] = {"name": ref["label"], "value": f"{ref['y']:.1f}%" if not dollars else money(ref["y"])}
    blob = json.dumps(data).replace("</", "<\\/")
    return "".join(out) + f'<script type="application/json">{blob}</script>'


def bar_chart(rows) -> str:
    """rows: list of (name, value, detail). Horizontal diverging bars around $0, largest first."""
    rows = sorted(rows, key=lambda r: -r[1])
    band, thick = 30, 20
    h = MT + band * len(rows) + MB
    lw, rw = 70, 90
    lo, hi = min(0.0, min(r[1] for r in rows)), max(0.0, max(r[1] for r in rows))
    pad = 64 if lo < 0 else 0                       # room for the value label left of a loss bar
    pw = W - lw - rw - pad
    ticks = nice_ticks(lo, hi, 5)
    lo, hi = ticks[0], ticks[-1]

    def X(v):
        return lw + pad + pw * (v - lo) / (hi - lo)
    out = [f'<svg viewBox="0 0 {W} {h}" role="img" aria-label="Net P/L by ETF, closed trades">']
    for t in ticks:
        col = "var(--axis)" if abs(t) < 1e-9 else "var(--grid)"
        out.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{MT - 4}" y2="{h - MB + 4}" stroke="{col}" stroke-width="1"/>')
        out.append(f'<text x="{X(t):.1f}" y="{h - MB + 22}" text-anchor="middle">{esc(tick_label(t, True))}</text>')
    x0 = X(0)
    for k, (name, v, detail) in enumerate(rows):
        yc = MT + band * k + band / 2
        y = yc - thick / 2
        L = abs(X(v) - x0)
        r = min(4.0, L)
        color = "--gain" if v >= 0 else "--loss"
        if v >= 0:
            d = (f"M{x0:.1f},{y:.1f} H{x0 + L - r:.1f} Q{x0 + L:.1f},{y:.1f} {x0 + L:.1f},{y + r:.1f} "
                 f"V{y + thick - r:.1f} Q{x0 + L:.1f},{y + thick:.1f} {x0 + L - r:.1f},{y + thick:.1f} H{x0:.1f} Z")
            tx, anchor = x0 + L + 6, "start"
        else:
            d = (f"M{x0:.1f},{y:.1f} H{x0 - L + r:.1f} Q{x0 - L:.1f},{y:.1f} {x0 - L:.1f},{y + r:.1f} "
                 f"V{y + thick - r:.1f} Q{x0 - L:.1f},{y + thick:.1f} {x0 - L + r:.1f},{y + thick:.1f} H{x0:.1f} Z")
            tx, anchor = x0 - L - 6, "end"
        out.append(f'<text x="{lw - 10}" y="{yc + 4:.1f}" text-anchor="end" class="lab">{esc(name)}</text>')
        out.append(f'<g class="bar" tabindex="0" data-name="{esc(name)}" data-value="{v:.2f}" data-color="{color}" '
                   f'data-detail="{esc(detail)}"><rect x="{min(x0, x0 + (L if v >= 0 else -L)) - 4:.1f}" '
                   f'y="{yc - band / 2:.1f}" width="{L + 8:.1f}" height="{band:.1f}" fill="transparent"/>'
                   f'<path d="{d}" fill="var({color})"/></g>')
        out.append(f'<text x="{tx:.1f}" y="{yc + 4:.1f}" text-anchor="{anchor}" class="lab">{esc(money(v))}</text>')
    out.append("</svg>")
    return "".join(out)


def table(header, rows, left=1) -> str:
    th = "".join(f'<th class="{"l" if i < left else ""}">{esc(h)}</th>' for i, h in enumerate(header))
    trs = "".join("<tr>" + "".join(f'<td class="{"l" if i < left else ""}">{esc(c)}</td>' for i, c in enumerate(r))
                  + "</tr>" for r in rows)
    return f'<div class="tablewrap"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


def tile(label, value, delta="", cls="") -> str:
    return (f'<div class="tile"><div class="l">{esc(label)}</div><div class="v {cls}">{esc(value)}</div>'
            f'<div class="d">{esc(delta)}</div></div>')


def build(pp, tr: pd.DataFrame) -> pathlib.Path:
    import paper  # noqa: F401  (constants)
    daily, spy = pp.daily, pp.spy
    eq = float(daily.equity.iloc[-1]) if len(daily) else 0.0
    spy_now = float(spy.iloc[-1]) if len(spy) else 0.0
    st = pp.rule_state(pp.last) if len(daily) else {"r7": 0.0, "streak": 0, "day_pnl": 0.0}
    n_closed = len(tr)
    wins = int((tr.pnl > 0).sum()) if n_closed else 0
    realized = float(tr.pnl.sum()) if n_closed else 0.0
    parts = []
    parts.append(f"""<h1>S5 practice paper run</h1>
<p class="sub">{esc(paper.STRATEGY_NAME)} · $500 sleeve, 5 slots · paper only, no broker · it can <b>never count toward
G2</b>. Data through {esc(pp.last.strftime('%a %d %b %Y'))}; built {esc(pp.now.strftime('%Y-%m-%d %H:%M %Z'))} by
<code>code/project/paper.py</code> from <code>journal/trades.csv</code> and <code>journal/paper/</code>.</p>""")
    diff = eq - spy_now
    parts.append(f"""<div class="card"><div class="hero"><div><div class="sub">S5 sleeve P/L since 15 Dec (closed + open)</div>
<div class="big">{esc(money(eq))}</div><div class="sub">{esc(f"{100 * eq / paper.CAPITAL:+.2f}% of $500")}</div></div>
<div class="tiles">
{tile("SPY control ($500 held from 16 Dec)", money(spy_now), f"{100 * spy_now / paper.CAPITAL:+.2f}%")}
{tile("S5 minus SPY control", money(diff), "ahead" if diff > 0 else "behind" if diff < 0 else "level",
      "up" if diff > 0 else "down" if diff < 0 else "")}
{tile("Closed trades", f"{n_closed}", f"realized {money(realized)}")}
{tile("Win rate", f"{100 * wins / n_closed:.0f}%" if n_closed else "n/a", f"{wins} of {n_closed}; backtest {BACKTEST_WIN_RATE:.0f}%")}
{tile("Open positions", f"{len(pp.res.open_positions)} of 5", f"${100 * len(pp.res.open_positions):.0f} deployed")}
{tile("R7 total stop measure", money(st["r7"]), f"pause at -$150 · R8: {st['streak']} of 3 losses")}
</div></div></div>""")

    # equity vs control
    if len(daily):
        labels = [d.strftime("%a %d %b %Y") for d in daily.index]
        xl = [d.strftime("%d %b") for d in daily.index]
        series = [{"name": "S5 sleeve (net, closed + open)", "short": "S5", "values": [round(float(v), 2) for v in daily.equity],
                   "color": "--accent", "emphasis": True},
                  {"name": "SPY control ($500 held)", "short": "SPY control",
                   "values": [round(float(v), 2) for v in spy.reindex(daily.index)], "color": "--context"}]
        svg = line_chart("eq", labels, series, xlabels=xl)
        rows = [[a, money(b), money(c), money(b - c)] for a, b, c in zip(labels, series[0]["values"], series[1]["values"])]
        parts.append(f"""<div class="card" data-line><h2 id="eq-t">P/L in dollars: S5 vs the SPY control</h2>
<p class="sub">Both on $500, marked at each close, after the 0.1% buy cost (the sell cost is charged when a trade closes).</p>
<div class="legend"><span><i class="key" style="background:var(--accent)"></i>S5 sleeve</span>
<span><i class="key" style="background:var(--context)"></i>SPY control</span></div>{svg}<div class="tip"></div>
<details><summary>Table view</summary>{table(["Close", "S5", "SPY control", "S5 minus SPY"], rows[::-1])}</details></div>""")

    # P/L by ETF
    parts.append('<div class="card" data-bars><h2>Net P/L by ETF, closed trades</h2>'
                 '<p class="sub">One strategy is on paper (S5), so "P/L per strategy" is the hero number above; '
                 'these bars split it by ETF. Blue = gain, red = loss.</p>')
    if n_closed:
        g = tr.groupby("ticker").agg(pnl=("pnl", "sum"), n=("pnl", "size"), w=("pnl", lambda x: int((x > 0).sum())))
        rows = [(t, float(r.pnl), f"{int(r.n)} trade(s), {int(r.w)} win(s)") for t, r in g.iterrows()]
        parts.append(bar_chart(rows) + '<div class="tip"></div>')
        parts.append("<details><summary>Table view</summary>" +
                     table(["ETF", "Trades", "Wins", "Net P/L"], [[t, int(r.n), int(r.w), money(r.pnl)]
                                                                  for t, r in g.sort_values("pnl", ascending=False).iterrows()])
                     + "</details>")
    else:
        parts.append('<div class="empty">No closed trades yet.</div>')
    parts.append("</div>")

    # win rate over time
    parts.append('<div class="card" data-line><h2 id="wr-t">Win rate after each closed trade</h2>'
                 f'<p class="sub">Running share of closed trades that made money, against the backtest\'s '
                 f'{BACKTEST_WIN_RATE:.1f}% (V1, 2014-2026). A high win rate is normal for S5; the losses are bigger '
                 f'than the wins, so the win rate alone says nothing about profit.</p>')
    if n_closed:
        t2 = tr.sort_values(["exit_date", "entry_date"]).reset_index(drop=True)
        cum = [round(100 * (t2.pnl.iloc[:k + 1] > 0).mean(), 1) for k in range(len(t2))]
        labels = [f"Trade {k + 1}: {t.trade_id} {t.ticker} exited {t.exit_date:%d %b} ({money(t.pnl)})"
                  for k, t in enumerate(t2.itertuples())]
        svg = line_chart("wr", labels, [{"name": "win rate so far", "short": "S5", "values": cum, "color": "--accent",
                                         "emphasis": True}], dollars=False, yrange=[0, 25, 50, 75, 100],
                         ref={"y": BACKTEST_WIN_RATE, "label": f"backtest {BACKTEST_WIN_RATE:.0f}%"},
                         xlabels=[f"#{k + 1}" for k in range(len(t2))])
        parts.append(svg + '<div class="tip"></div><details><summary>Table view</summary>' +
                     table(["Trade", "Win rate so far"], [[a, f"{b:.0f}%"] for a, b in zip(labels, cum)]) + "</details>")
    else:
        parts.append('<div class="empty">No closed trades yet.</div>')
    parts.append("</div>")

    # open positions
    pos = pp.positions
    parts.append('<div class="card"><h2>Open positions</h2>')
    if pos:
        parts.append(table(["ID", "ETF", "Entry", "Entry price", "Last close", "Open P/L", "Stop", "Target", "Day",
                            "Time exit (close of)"],
                           [[p["trade_id"], p["ticker"], p["entry_date"], f"{p['entry_price']:.2f}",
                             f"{p['last_close']:.2f}", money(p["open_pnl"]), f"{p['stop_price']:.2f}",
                             f"{p['target_price']:.2f}", f"{p['day_n']} of 20", p["time_exit_close_of"]] for p in pos], 2))
    else:
        parts.append('<div class="empty">None.</div>')
    no = pp.next_orders()
    acts = no[~no.order.str.startswith(("stop", "target"))]
    parts.append(f'<h2 style="margin-top:16px">Orders for the next session</h2>')
    parts.append(table(["Session", "ID", "ETF", "Order", "Price"], [[r.for_session, r.trade_id, r.ticker, r.order,
                                                                  r.price] for r in acts.itertuples()], 4)
                 if len(acts) else '<div class="empty">No new buys or sells (stops and targets stay in place).</div>')
    parts.append("</div>")

    # recent closed trades
    if n_closed:
        t3 = tr.sort_values(["exit_date", "entry_date"], ascending=False).head(15)
        parts.append('<div class="card"><h2>Recent closed trades</h2>' + table(
            ["ID", "ETF", "Entry", "Exit", "Days", "Exit reason", "Net P/L", "SPY same dates"],
            [[t.trade_id, t.ticker, f"{t.entry_date:%Y-%m-%d}", f"{t.exit_date:%Y-%m-%d}", int(t.hold_days),
              paper.EXIT_MAP.get(t.exit_reason, t.exit_reason), money(t.pnl), money(t.spy_pnl)] for t in t3.itertuples()], 2)
            + "</div>")
    parts.append('<p class="note">Educational practice run, not investment advice. Rules: journal/rules.md. '
                 'Weekly and monthly reports: reports/week-*.md and reports/month-*.md.</p>')
    page = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" '
            f'content="width=device-width,initial-scale=1"><title>S5 practice paper run · dashboard</title>'
            f'<style>{CSS}</style></head><body><div class="viz-root"><div class="wrap">{"".join(parts)}</div></div>'
            f'<script>{JS}</script></body></html>')
    path = pp.rep / "dashboard.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page)
    return path
