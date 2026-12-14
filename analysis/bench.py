"""Measures design-tokens-check. Run: python analysis/bench.py  -> analysis/results.json
1. build time vs number of color tokens (synthetic palettes, median of 5, in memory and with files written)
2. planted contrast failures: 400 random text/background pairs, ground truth from an independent
   28-digit Decimal implementation of the WCAG formula; count caught / missed / false positives
3. output sizes for the example palette
"""
import json
import platform
import random
import statistics
import sys
import tempfile
import time
from decimal import Decimal, getcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import design_tokens_check as dtc  # noqa: E402

getcontext().prec = 28
D = Decimal


def oracle_ratio(a, b):
    """Independent WCAG 2.x ratio in Decimal (sRGB threshold 0.03928 as in the original spec text)."""
    def lum(h):
        out = []
        for i in (1, 3, 5):
            c = D(int(h[i:i + 2], 16)) / 255
            out.append(c / D("12.92") if c <= D("0.03928") else ((c + D("0.055")) / D("1.055")) ** D("2.4"))
        return D("0.2126") * out[0] + D("0.7152") * out[1] + D("0.0722") * out[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + D("0.05")) / (lo + D("0.05"))


def hex_of(rgb):
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(v))) for v in rgb)


def rand_bg(rng):
    """Random tinted background, half light, half dark."""
    base = rng.uniform(0.80, 0.99) if rng.random() < 0.5 else rng.uniform(0.04, 0.22)
    tint = [base * (1 + rng.uniform(-0.06, 0.06)) for _ in range(3)]
    return hex_of([min(t, 1) * 255 for t in tint])


def fg_for(bg, target, rng):
    """Mix bg toward black/white until the ratio is close to target; hue-tinted so it is not pure gray."""
    end = (0, 0, 0) if dtc.luminance(bg) > 0.4 else (255, 255, 255)
    src = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    tint = [rng.uniform(-10, 10) for _ in range(3)]
    lo, hi = 0.0, 1.0
    for _ in range(40):
        t = (lo + hi) / 2
        c = hex_of([s + (e - s) * t + tint[i] * t * (1 - t) * 4 for i, (s, e) in enumerate(zip(src, end))])
        if dtc.contrast_ratio(c, bg) < target:
            lo = t
        else:
            hi = t
    return c


def planted(n=400, seed=7):
    rng = random.Random(seed)
    pairs = []
    for i in range(n):
        bg = rand_bg(rng)
        kind = i % 4
        # 0,1: clear fails 1.3-4.2 / 2: near-boundary 4.3-4.7 (both sides) / 3: clear passes 4.8-15
        target = [rng.uniform(1.3, 4.2), rng.uniform(1.3, 4.2), rng.uniform(4.3, 4.7), rng.uniform(4.8, 15)][kind]
        pairs.append((fg_for(bg, target, rng), bg))
    return pairs


def bench_planted():
    pairs = planted()
    toks = {"themes": {"t": {}}, "pairs": []}
    for i, (fg, bg) in enumerate(pairs):
        toks["themes"]["t"][f"f{i}"], toks["themes"]["t"][f"b{i}"] = fg, bg
        toks["pairs"].append({"fg": f"f{i}", "bg": f"b{i}", "level": "AA"})
    rows = dtc.check(toks)
    truth = [oracle_ratio(fg, bg) < D("4.5") for fg, bg in pairs]
    tool = [not r["ok"] for r in rows]
    border = sum(abs(oracle_ratio(fg, bg) - D("4.5")) < D("0.2") for fg, bg in pairs)
    max_diff = max(abs(float(oracle_ratio(fg, bg)) - r["ratio"]) for (fg, bg), r in zip(pairs, rows))
    return {"pairs": len(pairs), "oracle_fail": sum(truth), "caught": sum(t and o for t, o in zip(tool, truth)),
            "missed": sum(o and not t for t, o in zip(tool, truth)),
            "false_positive": sum(t and not o for t, o in zip(tool, truth)),
            "within_0.2_of_4.5": border, "max_ratio_diff_vs_oracle": max_diff}


def synthetic(n_tokens, seed=1):
    """n_tokens color tokens over 2 themes, one AA pair per 2 colors."""
    rng = random.Random(seed)
    per = n_tokens // 2
    themes = {t: {f"c{i}": hex_of([rng.randrange(256) for _ in range(3)]) for i in range(per)} for t in ("light", "dark")}
    pairs = [{"fg": f"c{i}", "bg": f"c{i + 1}"} for i in range(0, per - 1, 2)]
    return {"name": "bench", "themes": themes, "pairs": pairs, "scale": {"space": {str(i): f"{i}px" for i in range(20)}}}


def bench_time():
    out = []
    for n in (100, 1000, 10000, 100000):
        tok = synthetic(n)
        mem, disk = [], []
        for _ in range(5):
            t = time.perf_counter(); rows, _ = dtc.build(tok); mem.append(time.perf_counter() - t)
        with tempfile.TemporaryDirectory() as td:
            for _ in range(5):
                t = time.perf_counter(); dtc.build(tok, td); disk.append(time.perf_counter() - t)
        sizes = {f: len(s.encode()) for f, s in dtc.build(tok)[1].items()}
        out.append({"color_tokens": n, "pairs_checked": len(rows), "ms_in_memory": round(statistics.median(mem) * 1000, 1),
                    "ms_with_files": round(statistics.median(disk) * 1000, 1), "bytes": sizes})
    return out


def bench_example():
    g = json.loads((ROOT / "examples" / "tidepool.json").read_text(encoding="utf-8"))
    b = json.loads((ROOT / "examples" / "tidepool-bad.json").read_text(encoding="utf-8"))
    rows, files = dtc.build(g)
    brows = dtc.check(b)
    ts = []
    for _ in range(200):
        t = time.perf_counter(); dtc.build(g); ts.append(time.perf_counter() - t)
    return {"good_pairs": len(rows), "good_failed": sum(not r["ok"] for r in rows),
            "bad_pairs": len(brows), "bad_failed": sum(not r["ok"] for r in brows),
            "bytes": {f: len(s.encode()) for f, s in files.items()},
            "build_ms_median_200": round(statistics.median(ts) * 1000, 3)}


if __name__ == "__main__":
    res = {"machine": f"{platform.processor()} / Python {platform.python_version()} / {platform.system()}",
           "date": time.strftime("%Y-%m-%d"), "planted": bench_planted(), "time": bench_time(), "example": bench_example()}
    (ROOT / "analysis" / "results.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
