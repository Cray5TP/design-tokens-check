"""Runs the demo commands for real and writes terminal.html (typed-command animation). Then: python assets/src/gif.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent


def run(args, filt=None):
    out = subprocess.run([sys.executable, "-m", "design_tokens_check", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout
    lines = out.splitlines()
    return "\n".join(filt(lines)) if filt else out.rstrip("\n")


with tempfile.TemporaryDirectory() as td:
    o1 = run(["examples/tidepool-bad.json"], lambda ls: [l for l in ls if "FAIL" in l or "checked" in l])
    o2 = run(["examples/tidepool.json", "-o", td], lambda ls: [ls[-2], "wrote tokens.css, tokens.mjs, tokens.py, contrast.json to out/"])
    o3 = "\n".join((Path(td) / "tokens.css").read_text(encoding="utf-8").splitlines()[:4])
esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;")
def colour(o):
    return "\n".join(f"<span class='o'>{esc(l)}</span>" if "FAIL" in l else esc(l) for l in o.splitlines())
L = [["cmd", "python -m design_tokens_check examples/tidepool-bad.json | grep -E 'FAIL|checked'"], ["out", colour(o1)],
     ["cmd", "python -m design_tokens_check examples/tidepool.json -o out | tail -2"], ["out", esc(o2)],
     ["cmd", "head -4 out/tokens.css"], ["out", esc(o3)]]
page = (ROOT / "assets/src/terminal.tpl").read_text(encoding="utf-8").replace("__LINES__", json.dumps(L))
(HERE / "terminal.html").write_text(page, encoding="utf-8")
print("wrote terminal.html")
