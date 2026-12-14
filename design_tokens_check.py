"""design-tokens-check: one tokens.json in -> CSS custom properties, ESM, Python and a WCAG contrast report.

CLI:   design-tokens-check tokens.json [-o OUT_DIR] [--prefix dt] [--json]
Import: from design_tokens_check import load, resolve, check, build
Exit code 1 when any text/background pair misses its required contrast.
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

__version__ = "0.1.0"

# minimum contrast ratio per WCAG 2.x conformance level
LEVELS = {"AA": 4.5, "AA-large": 3.0, "AAA": 7.0, "AAA-large": 4.5}
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
_HEX = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
_OKLCH = re.compile(r"^oklch\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\)$")


class TokenError(ValueError):
    """Bad tokens.json (unknown color format, missing pair member, bad name ...)."""


# ---------- color math ----------
def _oklch_linear(L, C, h):
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l_, m_, s_ = L + 0.3963377774 * a + 0.2158037573 * b, L - 0.1055613458 * a - 0.0638541728 * b, L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def _in_gamut(rgb):
    return all(-1e-4 <= v <= 1 + 1e-4 for v in rgb)


def oklch_to_hex(L, C, h):
    """OKLCH -> sRGB hex. Out-of-gamut colors keep L and h and lose chroma (bisection)."""
    rgb = _oklch_linear(L, C, h)
    if not _in_gamut(rgb):
        lo, hi = 0.0, C
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if _in_gamut(_oklch_linear(L, mid, h)) else (lo, mid)
        rgb = _oklch_linear(L, lo, h)
    enc = [12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055 for v in (min(max(x, 0.0), 1.0) for x in rgb)]
    return "#" + "".join(f"{round(v * 255):02X}" for v in enc)


def parse_color(value):
    """'#RGB', '#RRGGBB' or 'oklch(L C h)' -> '#RRGGBB' (upper case)."""
    s = str(value).strip()
    m = _HEX.match(s)
    if m:
        d = m.group(1)
        d = "".join(c * 2 for c in d) if len(d) == 3 else d
        return "#" + d.upper()
    m = _OKLCH.match(s)
    if m:
        return oklch_to_hex(*(float(x) for x in m.groups()))
    raise TokenError(f"unsupported color {value!r}: use #RGB, #RRGGBB or oklch(L C h)")


def luminance(color):
    """WCAG 2.x relative luminance of a color string."""
    h = parse_color(color)
    ch = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    ch = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in ch]
    return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]


def contrast_ratio(a, b):
    """WCAG contrast ratio, 1.0 to 21.0, symmetric."""
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def fmt_ratio(r, need):
    """2 decimals; truncated instead of rounded when rounding would flip pass/fail (4.4996 must not read 4.50)."""
    s = round(r, 2)
    if (s >= need) != (r >= need):
        s = math.floor(r * 100) / 100
    return f"{s:.2f}"


# ---------- tokens.json ----------
def _name(n, where):
    if not isinstance(n, str) or not NAME_RE.match(n):
        raise TokenError(f"bad name {n!r} in {where}: use lower-case letters, digits, - and _")
    return n


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def resolve(tokens):
    """-> {theme: {name: '#RRGGBB'}} in file order. Validates names and colors."""
    themes = tokens.get("themes")
    if not isinstance(themes, dict) or not themes:
        raise TokenError('"themes" must be an object with at least one theme')
    return {_name(t, "themes"): {_name(k, f"theme {t}"): parse_color(v) for k, v in cols.items()} for t, cols in themes.items()}


def scale(tokens):
    """Non-color tokens: {"space": {"1": "4px"}} -> validated copy."""
    out = {}
    for g, items in (tokens.get("scale") or {}).items():
        out[_name(g, "scale")] = {}
        for k, v in items.items():
            if isinstance(v, bool) or not isinstance(v, (str, int, float)):
                raise TokenError(f"scale.{g}.{k} must be a string or number")
            out[g][_name(k, f"scale.{g}")] = v
    return out


# ---------- contrast check ----------
def check(tokens, resolved=None):
    """One row per (theme, pair). ok = ratio >= the pair's required minimum (level or explicit min)."""
    res = resolved or resolve(tokens)
    pairs = tokens.get("pairs")
    if not pairs:
        raise TokenError('"pairs" is empty: list the text/background pairs to check')
    rows = []
    for p in pairs:
        level = p.get("level", "AA")
        if level not in LEVELS and "min" not in p:
            raise TokenError(f"unknown level {level!r}: use {', '.join(LEVELS)} or give a numeric min")
        need = float(p["min"]) if "min" in p else LEVELS[level]
        for theme, cols in res.items():
            if p.get("theme") not in (None, theme):
                continue
            for k in (p["fg"], p["bg"]):
                if k not in cols:
                    raise TokenError(f"pair {p['fg']}/{p['bg']}: color {k!r} missing in theme {theme!r}")
            r = contrast_ratio(cols[p["fg"]], cols[p["bg"]])
            rows.append({"theme": theme, "fg": p["fg"], "bg": p["bg"], "fg_hex": cols[p["fg"]], "bg_hex": cols[p["bg"]],
                         "ratio": r, "required": need, "level": "min" if "min" in p else level, "ok": r >= need,
                         "AA": r >= 4.5, "AA-large": r >= 3.0, "AAA": r >= 7.0, "AAA-large": r >= 4.5})
    return rows


def report_text(rows):
    yn = lambda b: "yes" if b else "no"
    out = [f"{'theme':<8} {'text / background':<24} {'ratio':>6} {'need':>5}  {'AA':<3} {'AA-lg':<5} {'AAA':<3}  result"]
    for r in rows:
        out.append(f"{r['theme']:<8} {r['fg'] + ' / ' + r['bg']:<24} {fmt_ratio(r['ratio'], r['required']):>6} {r['required']:>5.1f}  "
                   f"{yn(r['AA']):<3} {yn(r['AA-large']):<5} {yn(r['AAA']):<3}  {'pass' if r['ok'] else 'FAIL'}")
    bad = sum(not r["ok"] for r in rows)
    out.append(f"{len(rows)} pairs checked, {bad} failed")
    return "\n".join(out)


def report_json(rows):
    return json.dumps([{**r, "ratio": round(r["ratio"], 4)} for r in rows], indent=2)


# ---------- emitters ----------
def emit_css(tokens, resolved, prefix="dt"):
    L = ["/* generated by design-tokens-check - edit tokens.json, not this file */"]
    for i, (t, cols) in enumerate(resolved.items()):
        sel = f':root, [data-theme="{t}"]' if i == 0 else f'[data-theme="{t}"]'
        L += [sel + " {"] + [f"  --{prefix}-{k.replace('_', '-')}: {v};" for k, v in cols.items()] + ["}"]
    sc = scale(tokens)
    if sc:
        L += [":root {"] + [f"  --{prefix}-{g}-{k.replace('_', '-')}: {v};" for g, items in sc.items() for k, v in items.items()] + ["}"]
    return "\n".join(L) + "\n"


def _data(tokens, resolved):
    return json.dumps(tokens.get("name", "tokens")), json.dumps(tokens.get("version", "0.0.0")), \
        json.dumps(resolved, indent=2), json.dumps(scale(tokens), indent=2)


def emit_js(tokens, resolved):
    n, v, th, sc = _data(tokens, resolved)
    return (f"// generated by design-tokens-check - edit tokens.json, not this file\n"
            f"export const name = {n};\nexport const version = {v};\nexport const themes = {th};\nexport const scale = {sc};\n"
            f"export default {{ name, version, themes, scale }};\n")


def emit_py(tokens, resolved):
    n, v, th, sc = _data(tokens, resolved)   # strings and numbers only, so JSON is valid Python
    return (f"# generated by design-tokens-check - edit tokens.json, not this file\n"
            f"NAME = {n}\nVERSION = {v}\nTHEMES = {th}\nSCALE = {sc}\n")


def build(tokens, out_dir=None, prefix="dt"):
    """Resolve + check + emit. Returns (rows, {filename: text}); writes the files when out_dir is given."""
    if not NAME_RE.match(prefix):
        raise TokenError(f"bad prefix {prefix!r}")
    res = resolve(tokens)
    rows = check(tokens, res)
    files = {"tokens.css": emit_css(tokens, res, prefix), "tokens.mjs": emit_js(tokens, res),
             "tokens.py": emit_py(tokens, res), "contrast.json": report_json(rows) + "\n"}
    if out_dir:
        d = Path(out_dir)
        d.mkdir(parents=True, exist_ok=True)
        for f, text in files.items():
            (d / f).write_bytes(text.encode("utf-8"))   # bytes: same output on every OS
    return rows, files


def main(argv=None):
    ap = argparse.ArgumentParser(prog="design-tokens-check", description=__doc__.split("\n")[0])
    ap.add_argument("tokens", help="path to tokens.json")
    ap.add_argument("-o", "--out", help="write tokens.css, tokens.mjs, tokens.py, contrast.json here")
    ap.add_argument("--prefix", default="dt", help="CSS variable prefix (default dt)")
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    a = ap.parse_args(argv)
    try:
        rows, _ = build(load(a.tokens), a.out, a.prefix)
    except (TokenError, OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(report_json(rows) if a.json else report_text(rows))
    if a.out and not a.json:
        print(f"wrote tokens.css, tokens.mjs, tokens.py, contrast.json to {a.out}")
    return 1 if any(not r["ok"] for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
