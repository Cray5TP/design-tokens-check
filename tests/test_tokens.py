import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import design_tokens_check as dtc  # noqa: E402

EX = Path(__file__).resolve().parent.parent / "examples"
GOOD = json.loads((EX / "tidepool.json").read_text(encoding="utf-8"))
BAD = json.loads((EX / "tidepool-bad.json").read_text(encoding="utf-8"))


# ---- contrast math against published WCAG reference values ----
@pytest.mark.parametrize("a,b,expected", [
    ("#000000", "#FFFFFF", 21.0),
    ("#FFFFFF", "#FFFFFF", 1.0),
    ("#777", "#fff", 4.48),        # the classic "just fails AA" gray
    ("#767676", "#FFFFFF", 4.54),  # the darkest gray that passes AA on white
    ("#777777", "#000000", 4.69),
    ("#0000FF", "#FFFFFF", 8.59),
])
def test_ratio_reference_values(a, b, expected):
    assert round(dtc.contrast_ratio(a, b), 2) == expected
    assert dtc.contrast_ratio(a, b) == dtc.contrast_ratio(b, a)


def test_failing_pair_detected():
    rows = dtc.check({"themes": {"t": {"fg": "#777", "bg": "#fff"}}, "pairs": [{"fg": "fg", "bg": "bg"}]})
    assert not rows[0]["ok"] and not rows[0]["AA"] and rows[0]["AA-large"] and not rows[0]["AAA"]


def test_threshold_is_exact_not_rounded():
    # #777 is 4.478 (prints 4.48) and must still fail 4.5; the printed value must not read 4.50 for a fail
    assert dtc.fmt_ratio(4.4996, 4.5) == "4.49"
    assert dtc.fmt_ratio(4.4781, 4.5) == "4.48"
    assert dtc.contrast_ratio("#767676", "#fff") >= 4.5


def test_levels_and_explicit_min():
    cols = {"themes": {"t": {"fg": "#767676", "bg": "#FFFFFF"}}}
    ok = lambda pair: dtc.check({**cols, "pairs": [pair]})[0]["ok"]
    assert ok({"fg": "fg", "bg": "bg", "level": "AA"})
    assert not ok({"fg": "fg", "bg": "bg", "level": "AAA"})
    assert ok({"fg": "fg", "bg": "bg", "level": "AA-large"})
    assert not ok({"fg": "fg", "bg": "bg", "min": 4.6})


def test_oklch_and_short_hex():
    assert dtc.parse_color("oklch(1 0 0)") == "#FFFFFF"
    assert dtc.parse_color("oklch(0 0 0)") == "#000000"
    assert dtc.parse_color("oklch(0.5 0 0)") == "#636363"
    assert dtc.parse_color("#abc") == "#AABBCC"
    # out of gamut chroma is reduced, not wrapped
    assert re.fullmatch(r"#[0-9A-F]{6}", dtc.parse_color("oklch(0.7 0.4 150)"))


@pytest.mark.parametrize("bad", ["red", "#12", "rgb(1,2,3)", "oklch(1 2)"])
def test_bad_color_rejected(bad):
    with pytest.raises(dtc.TokenError):
        dtc.parse_color(bad)


def test_bad_names_and_missing_members():
    with pytest.raises(dtc.TokenError):
        dtc.resolve({"themes": {"t": {"Bad Name": "#fff"}}})
    with pytest.raises(dtc.TokenError):
        dtc.check({"themes": {"t": {"a": "#fff"}}, "pairs": [{"fg": "a", "bg": "nope"}]})
    with pytest.raises(dtc.TokenError):
        dtc.check({"themes": {"t": {"a": "#fff"}}, "pairs": []})


# ---- example palettes ----
def test_good_example_passes_and_bad_fails():
    assert all(r["ok"] for r in dtc.check(GOOD))
    bad = [r for r in dtc.check(BAD) if not r["ok"]]
    assert len(bad) == 13  # planted in examples/tidepool-bad.json


# ---- outputs ----
def test_build_is_deterministic(tmp_path):
    _, a = dtc.build(GOOD, tmp_path / "a")
    _, b = dtc.build(GOOD, tmp_path / "b")
    assert a == b
    for f in a:
        assert (tmp_path / "a" / f).read_bytes() == (tmp_path / "b" / f).read_bytes()


def test_round_trip_css_py_js(tmp_path):
    rows, files = dtc.build(GOOD, tmp_path)
    res = dtc.resolve(GOOD)
    # CSS: every variable parses back to the resolved hex
    css = files["tokens.css"]
    blocks = re.findall(r"(\S[^{}]*)\{([^}]*)\}", css)
    got = {}
    for sel, body in blocks:
        m = re.search(r'data-theme="(\w+)"', sel)
        if m:
            got[m.group(1)] = {k.replace("-", "_"): v for k, v in re.findall(r"--dt-([\w-]+): (#[0-9A-F]{6});", body)}
    assert got == res
    assert "--dt-space-4: 16px;" in css and "--dt-radius-pill: 999px;" in css
    assert css.index(":root, [data-theme=\"light\"]") < css.index('[data-theme="dark"]')
    # Python module
    ns = {}
    exec(files["tokens.py"], ns)
    assert ns["THEMES"] == res and ns["SCALE"] == dtc.scale(GOOD) and ns["NAME"] == "tidepool"
    # ESM text -> JSON
    m = re.search(r"export const themes = (\{.*?\n\});", files["tokens.mjs"], re.S)
    assert json.loads(m.group(1)) == res
    # report JSON
    assert len(json.loads(files["contrast.json"])) == len(rows) == 18


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_esm_imports_in_node(tmp_path):
    dtc.build(GOOD, tmp_path)
    code = "import t, {themes} from './tokens.mjs'; console.log(themes.dark.accent, t.name)"
    r = subprocess.run(["node", "--input-type=module", "-e", code], cwd=tmp_path, capture_output=True, text=True)
    assert r.stdout.split() == [dtc.resolve(GOOD)["dark"]["accent"], "tidepool"], r.stderr


def test_prefix(tmp_path):
    _, files = dtc.build(GOOD, prefix="brand")
    assert "--brand-ink:" in files["tokens.css"] and "--dt-" not in files["tokens.css"]


# ---- CLI ----
def test_cli_exit_codes(tmp_path, capsys):
    assert dtc.main([str(EX / "tidepool.json"), "-o", str(tmp_path)]) == 0
    assert (tmp_path / "tokens.css").exists()
    assert dtc.main([str(EX / "tidepool-bad.json")]) == 1
    assert "FAIL" in capsys.readouterr().out
    assert dtc.main([str(tmp_path / "missing.json")]) == 2
    assert dtc.main([str(EX / "tidepool.json"), "--json"]) == 0
