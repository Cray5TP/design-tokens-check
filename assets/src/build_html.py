"""Writes the HTML sources of the README figures from analysis/results.json and the example palettes.
Run: python analysis/bench.py && python assets/src/build_html.py && python assets/src/render.py"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "analysis"))
import design_tokens_check as dtc  # noqa: E402
import bench  # noqa: E402

R = json.loads((ROOT / "analysis" / "results.json").read_text(encoding="utf-8"))
P, T, E = R["planted"], R["time"], R["example"]
GOOD = json.loads((ROOT / "examples" / "tidepool.json").read_text(encoding="utf-8"))
BAD = json.loads((ROOT / "examples" / "tidepool-bad.json").read_text(encoding="utf-8"))
HEAD = '<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css">\n<style>\n%s\n</style></head><body>%s</body></html>'
FAIL, OK = "var(--sonnet)", "var(--haiku)"
ms = {t["color_tokens"]: t for t in T}


def w(name, css, body):
    (HERE / f"{name}.html").write_text(HEAD % (css, body), encoding="utf-8")


# ---- hero ----
w("hero", """
.frame{width:1280px;height:640px;padding:64px 72px;display:grid;grid-template-columns:1.2fr 1fr;gap:56px;align-items:center}
h1{font:800 58px/1.04 Inter;letter-spacing:-.035em;margin:22px 0 20px}
h1 em{font-style:normal;background:linear-gradient(90deg,var(--haiku),var(--opus));-webkit-background-clip:text;color:transparent}
p.sub{font:400 20px/1.45 Inter;color:var(--text-secondary);max-width:560px}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin-top:30px}
.stat{padding:36px 36px 30px;position:relative}
.stat .big{font:700 88px/1 'JetBrains Mono';letter-spacing:-.04em;margin:14px 0 10px}
.stat .lbl{font:500 18px/1.4 Inter}.stat .note{font:400 14px/1.5 Inter;color:var(--text-secondary);margin-top:8px}
.bars{margin-top:24px;display:grid;gap:10px}.bar{height:14px;border-radius:4px}
.row{display:flex;justify-content:space-between;font:500 13px 'JetBrains Mono';color:var(--text-secondary);margin-bottom:5px}.row b{color:var(--text-primary);font-weight:500}
.badge{position:absolute;top:22px;right:22px;font:600 12px 'JetBrains Mono';color:#0b0c0e;background:var(--haiku);padding:5px 9px;border-radius:6px}
""", f"""<div class="frame"><div>
<div class="eyebrow">tokens.json · design-tokens-check</div>
<h1>Your palette<br>fails WCAG.<br><em>Know at build time.</em></h1>
<p class="sub">One tokens.json in. CSS variables, ESM, Python and a per-pair contrast report out. Exit code 1 when a pair misses its level.</p>
<div class="chips"><span class="chip">tokens.css</span><span class="chip">tokens.mjs</span><span class="chip">tokens.py</span><span class="chip">contrast.json</span></div></div>
<div class="card stat"><span class="badge">MEASURED</span>
<div class="eyebrow">{P['pairs']} random pairs · {P['oracle_fail']} below AA 4.5</div>
<div class="big">{P['caught']}/{P['oracle_fail']}</div>
<div class="lbl">failing pairs caught, {P['false_positive']} false alarms</div>
<div class="bars">
<div><div class="row"><span>below AA (independent Decimal check)</span><b>{P['oracle_fail']}</b></div><div class="bar" style="background:{FAIL};width:100%"></div></div>
<div><div class="row"><span>flagged by design-tokens-check</span><b>{P['caught']}</b></div><div class="bar" style="background:{OK};width:{100 * P['caught'] / P['oracle_fail']:.1f}%"></div></div></div>
<div class="note">{ms[10000]['color_tokens']:,} color tokens build in {ms[10000]['ms_in_memory']:.0f} ms. Reproduce: <span class="mono" style="color:var(--text-primary)">python analysis/bench.py</span></div></div></div>""")

# ---- results: contrast matrix of the draft palette ----
TEXTS = ["ink", "muted", "accent", "warm", "danger", "on_accent"]
BGS = ["bg", "surface", "accent"]
rows = dtc.check(BAD)
by = {(r["theme"], r["fg"], r["bg"]): r for r in rows}


def cell(theme, fg, bg):
    r = by.get((theme, fg, bg))
    if not r:
        return '<div class="cell none">–</div>'
    ok = r["ok"]
    return (f'<div class="cell" style="background:{r["bg_hex"]};border-color:{OK if ok else FAIL}">'
            f'<div class="aa" style="color:{r["fg_hex"]}">Aa</div>'
            f'<div class="pill" style="color:{OK if ok else FAIL}">{dtc.fmt_ratio(r["ratio"], r["required"])} / {r["required"]:g} {"pass" if ok else "FAIL"}</div></div>')


def matrix(theme):
    h = '<div class="m"><div class="mh">' + theme + '</div><div class="g"><div></div>' + "".join(f'<div class="ch">on {b}</div>' for b in BGS)
    for t in TEXTS:
        h += f'<div class="rh">{t}</div>' + "".join(cell(theme, t, b) for b in BGS)
    return h + "</div></div>"


nfail = sum(not r["ok"] for r in rows)
w("results", """
.frame{width:1280px;height:720px;padding:44px 56px}
h2{font:700 36px/1.1 Inter;letter-spacing:-.025em;margin:12px 0 6px}.lead{font:400 17px Inter;color:var(--text-secondary)}
.ms{display:grid;grid-template-columns:1fr 1fr;gap:34px;margin-top:22px}
.mh{font:600 14px 'JetBrains Mono';color:var(--text-secondary);margin-bottom:8px;text-transform:uppercase;letter-spacing:.08em}
.g{display:grid;grid-template-columns:78px repeat(3,1fr);gap:7px;align-items:stretch}
.ch{font:500 12px 'JetBrains Mono';color:var(--text-tertiary);text-align:center;padding-bottom:2px}
.rh{font:500 13px 'JetBrains Mono';color:var(--text-secondary);display:flex;align-items:center}
.cell{border:2px solid;border-radius:10px;height:66px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;position:relative}
.cell .aa{font:800 26px/1 Inter}
.cell .pill{font:600 11px 'JetBrains Mono';background:#0b0c0e;padding:3px 7px;border-radius:5px}
.cell.none{border:1px dashed var(--line);color:var(--text-tertiary);font:400 16px 'JetBrains Mono'}
.foot{margin-top:16px}
""", f"""<div class="frame"><div class="eyebrow">MEASURED · examples/tidepool-bad.json · each cell = real colors, ratio / required</div>
<h2>{nfail} of {len(rows)} text pairs in the draft palette fail their level</h2>
<div class="lead">The same 9 pairs in a light and a dark theme. Green border = pass, orange = FAIL. The "Aa" is drawn in the actual text color.</div>
<div class="ms">{matrix('light')}{matrix('dark')}</div>
<div class="foot">design-tokens-check examples/tidepool-bad.json  →  exit code 1 · AA text needs 4.5, large text 3.0, AAA text 7.0</div></div>""")


# ---- small figures ----
def fig(name, title, sub, svg):
    w(name, ".frame{width:640px;height:480px;padding:26px 30px}h3{font:700 22px/1.2 Inter;letter-spacing:-.02em;margin:10px 0 4px}.s{font:400 13px Inter;color:var(--text-secondary)}svg{margin-top:8px}text{font-family:'JetBrains Mono',monospace}",
      f'<div class="frame"><div class="eyebrow">MEASURED</div><h3>{title}</h3><div class="s">{sub}</div>{svg}</div>')


# fig1: build time vs tokens (log-log)
X0, X1, Y0, Y1 = 70, 600, 330, 40
def px(n): return X0 + (math.log10(n) - 2) / 3 * (X1 - X0 - 20)
def py(v): return Y0 - (math.log10(v) + 0.2) / 4.0 * (Y0 - Y1)
svg = '<svg width="580" height="330" viewBox="40 20 580 370">'
for v in (1, 10, 100, 1000):
    svg += f'<line x1="{X0}" x2="{X1}" y1="{py(v):.1f}" y2="{py(v):.1f}" stroke="#2a2a2a"/><text x="{X0 - 8}" y="{py(v) + 4:.1f}" fill="#9c9c9c" font-size="12" text-anchor="end">{v} ms</text>'
pts = []
for n in (100, 1000, 10000, 100000):
    v = ms[n]["ms_in_memory"]
    pts.append(f"{px(n):.1f},{py(v):.1f}")
    svg += f'<circle cx="{px(n):.1f}" cy="{py(v):.1f}" r="5" fill="{OK}"/><text x="{px(n):.1f}" y="{py(v) - 12:.1f}" fill="#efefef" font-size="13" font-weight="700" text-anchor="middle">{v:g} ms</text>'
    svg += f'<text x="{px(n):.1f}" y="{Y0 + 22}" fill="#9c9c9c" font-size="12" text-anchor="middle">{n:,}</text>'
svg = svg.replace("<circle", f'<polyline points="{" ".join(pts)}" fill="none" stroke="{OK}" stroke-width="2.5"/><circle', 1)
svg += f'<text x="{(X0 + X1) / 2}" y="{Y0 + 46}" fill="#6f6f6f" font-size="12" text-anchor="middle">color tokens (half of them checked as pairs)</text></svg>'
fig("fig1-build-time", "Build time grows linearly", f"Parse + contrast check + 4 outputs, median of 5 runs. {ms[100000]['ms_in_memory'] / 1000:.1f} s for 100,000 tokens.", svg)

# fig2: sorted ratios of planted pairs, colored by tool verdict
pairs = bench.planted()
vals = sorted(dtc.contrast_ratio(a, b) for a, b in pairs)
Y2 = lambda r: 330 - (min(r, 15) - 1) / 14 * 270
svg = '<svg width="580" height="330" viewBox="40 20 580 370">'
for r in (1, 4.5, 8, 12, 15):
    c = FAIL if r == 4.5 else "#2a2a2a"
    svg += f'<line x1="70" x2="600" y1="{Y2(r):.1f}" y2="{Y2(r):.1f}" stroke="{c}" stroke-dasharray="{"5 4" if r == 4.5 else "0"}"/><text x="62" y="{Y2(r) + 4:.1f}" fill="{FAIL if r == 4.5 else "#9c9c9c"}" font-size="12" text-anchor="end">{r:g}</text>'
for i, r in enumerate(vals):
    svg += f'<circle cx="{72 + i / (len(vals) - 1) * 526:.1f}" cy="{Y2(r):.1f}" r="2.6" fill="{FAIL if r < 4.5 else OK}"/>'
svg += f'<text x="{72 + 8}" y="{Y2(4.5) + 24:.1f}" fill="{FAIL}" font-size="13">flagged: {P["caught"]}</text><text x="330" y="{Y2(9):.1f}" fill="{OK}" font-size="13" text-anchor="middle">passed: {P["pairs"] - P["oracle_fail"]}</text>'
svg += '<text x="335" y="372" fill="#6f6f6f" font-size="12" text-anchor="middle">400 generated pairs, sorted by ratio</text></svg>'
fig("fig2-planted", f"{P['caught']} of {P['oracle_fail']} failing pairs flagged", f"{P['missed']} missed, {P['false_positive']} false alarms. {P['within_0.2_of_4.5']} pairs lie within 0.2 of the 4.5 line. Generated, not real UI.", svg)

# fig3: output sizes of the example palette
b = E["bytes"]
mx = max(b.values())
svg = '<svg width="580" height="280" viewBox="0 0 580 280">'
for i, (f, v) in enumerate(b.items()):
    y = 20 + i * 62
    svg += f'<text x="0" y="{y + 20}" fill="#efefef" font-size="14">{f}</text><rect x="130" y="{y}" width="{v / mx * 330:.0f}" height="28" rx="5" fill="{OK if f != "contrast.json" else "#338ced"}"/><text x="{130 + v / mx * 330 + 10:.0f}" y="{y + 20}" fill="#9c9c9c" font-size="14">{v:,} B</text>'
svg += '</svg>'
fig("fig3-sizes", "Output sizes: a 2-theme, 18-pair palette", f"examples/tidepool.json builds all four files in {E['build_ms_median_200']:.2f} ms (median of 200).", svg)

# fig4: level pass counts, good vs draft palette
def lv(rs): return [sum(r[k] for r in rs) for k in ("AA-large", "AA", "AAA")]
g, d = lv(dtc.check(GOOD)), lv(dtc.check(BAD))
svg = '<svg width="580" height="290" viewBox="0 0 580 290">'
for j, (lab, ga, da) in enumerate(zip(("AA large (3.0)", "AA (4.5)", "AAA (7.0)"), g, d)):
    x = 40 + j * 180
    for k, (v, col, nm) in enumerate(((ga, OK, "tidepool"), (da, FAIL, "draft"))):
        h = v / 18 * 190
        svg += f'<rect x="{x + k * 62}" y="{220 - h:.0f}" width="54" height="{h:.0f}" rx="4" fill="{col}"/><text x="{x + k * 62 + 27}" y="{212 - h:.0f}" fill="#efefef" font-size="14" font-weight="700" text-anchor="middle">{v}</text><text x="{x + k * 62 + 27}" y="240" fill="#9c9c9c" font-size="12" text-anchor="middle">{nm}</text>'
    svg += f'<text x="{x + 58}" y="268" fill="#efefef" font-size="13" text-anchor="middle">{lab}</text>'
svg += '</svg>'
fig("fig4-levels", "Pairs passing each WCAG level (of 18)", "Same 18 pairs, passing palette vs the draft with planted problems.", svg)
print("html written")
