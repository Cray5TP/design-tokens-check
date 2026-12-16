<p align="center"><img src="assets/hero.png" alt="Your palette fails WCAG. Know at build time. 257 of 257 failing pairs caught, measured." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-21_passing-00a888?style=flat-square" alt="21 tests passing">
  <img src="https://img.shields.io/badge/dependencies-none-e76624?style=flat-square" alt="no dependencies">
</p>

<h1 align="center">🎯 257 of 257 failing color pairs caught,<br>0 false alarms.</h1>

<h3 align="center">One <code>tokens.json</code> in. CSS variables, ESM, Python and a per-pair WCAG contrast report out, and exit code 1 when a pair misses its level.<br>Measured on 400 generated pairs against an independent Decimal implementation.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🎯 257/257</h2><b>pairs below AA caught</b><br><sub>0 missed, 0 false alarms, 97 pairs within 0.2 of the 4.5 line</sub></td>
<td align="center" width="33%"><h2>⚡ 96 ms</h2><b>for 10,000 color tokens</b><br><sub>parse + 5,000 contrast checks + 4 outputs</sub></td>
<td align="center" width="33%"><h2>🚨 13 of 18</h2><b>pairs fail in the draft palette</b><br><sub>the example palette with planted problems, exit code 1</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="#%EF%B8%8F-limits">⚠️ Limits</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Contrast matrix of the draft palette: 13 of 18 pairs fail" width="100%"></p>

## 🌱 New here?

Websites and apps keep their colors in a list (a "design token" file). Light gray text on a white background looks stylish but many people cannot read it, and nobody notices until someone complains. design-tokens-check reads your color list, writes it out in the formats web and Python code use, and checks every text-on-background pair against the international accessibility rule (WCAG). If a pair is too hard to read, the check fails like a failing test, so the problem is caught before release. It suits designers and developers who maintain a palette. **257 of 257** means we made 400 test pairs, 257 of which really were too low-contrast, and the tool flagged all 257 and flagged nothing else.

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

The 18 text and background pairs of `examples/tidepool-bad.json` as swatches (left) and with the checker's ratio and verdict per pair (right): 13 fail their WCAG level. Regenerate with `python analysis/before_after.py`.

## 🤔 Why

Design tokens usually live in a JSON file, get copied into CSS, JS and Python by hand or by a build script, and nobody checks whether the muted text color is readable on the background until a user complains. `design-tokens-check` is a single-file tool with no dependencies that does both jobs in one pass: it writes the outputs and checks the text/background pairs you declare, so a low-contrast palette fails the build.

| You get | File | Notes |
|---|---|---|
| CSS custom properties | `tokens.css` | one block per theme, `[data-theme="dark"]`; the first theme is also `:root` |
| ES module | `tokens.mjs` | `import tokens, { themes, scale } from "./tokens.mjs"` |
| Python module | `tokens.py` | `THEMES`, `SCALE`, plain dicts, no imports |
| Contrast report | `contrast.json` + terminal table | ratio per pair, AA / AA-large / AAA, required level, pass or FAIL |

Colors can be `#RGB`, `#RRGGBB` or `oklch(L C h)` (converted to sRGB hex; out-of-gamut colors lose chroma, not lightness).

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="Running design-tokens-check on the draft palette (13 failures) and the passing palette" width="88%"></p>

```sh
pip install git+https://github.com/Cray5TP/design-tokens-check
design-tokens-check examples/tidepool-bad.json          # table, exit code 1
design-tokens-check examples/tidepool.json -o dist      # also writes tokens.css, tokens.mjs, tokens.py, contrast.json
```

No install needed either: it is one file, `python design_tokens_check.py tokens.json`. Options: `--prefix brand` changes `--dt-` to `--brand-`, `--json` prints the report as JSON. Exit codes: 0 all pairs pass, 1 at least one pair fails, 2 bad input.

As a library:

```python
from design_tokens_check import load, build

rows, files = build(load("tokens.json"), out_dir="dist")   # out_dir=None: only return the texts
failed = [r for r in rows if not r["ok"]]                   # r["ratio"], r["required"], r["AA"], r["AAA"] ...
```

`tokens.json`:

```json
{
  "name": "tidepool", "version": "1.0.0",
  "themes": {
    "light": { "bg": "#F2F7F7", "ink": "#12303A", "muted": "#4A6670" },
    "dark":  { "bg": "#0F1E24", "ink": "#E6F2F2", "muted": "#9DB6BC" }
  },
  "scale": { "space": { "1": "4px", "2": "8px" } },
  "pairs": [
    { "fg": "ink",   "bg": "bg", "level": "AAA" },
    { "fg": "muted", "bg": "bg" }
  ]
}
```

`level` is `AA` (4.5, the default), `AA-large` (3.0), `AAA` (7.0) or `AAA-large` (4.5). Use `"min": 3` for any other threshold (for example UI components). Add `"theme": "dark"` to check a pair in one theme only.

## 📊 Results

All numbers come from `python analysis/bench.py` (raw output in [analysis/results.json](analysis/results.json)), run on 2026-12-14 on an AMD64 Family 25 CPU, Python 3.12.8, Windows 11. Times are medians of 5 runs (200 for the example palette).

- **257 of 257.** 400 generated text/background pairs (random light and dark tinted backgrounds, foregrounds built to land at a chosen ratio: 200 clearly failing, 100 aimed at 4.3 to 4.7, 100 clearly passing). The ground truth is a separate Decimal implementation of the WCAG formula in `analysis/bench.py`. 257 pairs are below 4.5; the tool flags all 257 and nothing else. The largest difference between the two ratios is 4e-15.
- **Fast enough to ignore.** 1 ms for 100 tokens, 8 ms for 1,000, 96 ms for 10,000, 1.1 s for 100,000. The example palette (2 themes, 18 pairs) builds in 0.41 ms.
- **A bad palette is obvious.** In `examples/tidepool-bad.json`, 13 of 18 pairs fail their level; the passing twin `examples/tidepool.json` has 0 failures. Pairs passing AA: 18 vs 5.

<table><tr>
<td width="50%"><img src="assets/fig1-build-time.png" alt="Fig. 1 build time"><br><sub><b>Fig. 1</b> Build time vs number of color tokens, log-log: 1 ms to 1.1 s.</sub></td>
<td width="50%"><img src="assets/fig2-planted.png" alt="Fig. 2 planted failures"><br><sub><b>Fig. 2</b> 400 generated pairs sorted by ratio: 257 flagged, 143 passed, 0 wrong.</sub></td>
</tr><tr>
<td><img src="assets/fig3-sizes.png" alt="Fig. 3 output sizes"><br><sub><b>Fig. 3</b> Output sizes for the 2-theme example: 822 B CSS, 938 B ESM, 832 B Python, 4.9 KB report.</sub></td>
<td><img src="assets/fig4-levels.png" alt="Fig. 4 passes per level"><br><sub><b>Fig. 4</b> Pairs passing AA-large, AA and AAA (of 18): passing palette vs draft.</sub></td>
</tr></table>

**What good vs. bad looks like:** a contrast ratio runs from 1 (identical colors, invisible) to 21 (black on white). Normal text should reach at least 4.5 (level AA); 7 (AAA) is better still; big text can get by with 3. So a higher ratio is better, and anything under its required level is a FAIL. For the benchmark, you want "missed" and "false alarms" both at 0. For speed, lower is better, and 96 ms for 10,000 colors is far beyond what any real palette needs.

Run the tests with `python -m pytest` (21 tests, offline, 0.2 s): contrast math against published reference values (`#777` on white is 4.48, `#767676` is 4.54, black on white is 21), a failing pair is detected, the 4.5 threshold is applied to the exact ratio and not the rounded one, round trips of the CSS / Python / ESM output back to the input colors (the ESM file is also imported in Node when it is installed), and byte-identical output on repeated builds.

## ⚙️ How it works

1. Every color is parsed to `#RRGGBB`. Names must be lower-case letters, digits, `-` or `_`, so they are safe as CSS variable names.
2. For each declared pair and theme, the WCAG 2.x relative luminance gives `(L1 + 0.05) / (L2 + 0.05)`. The pass/fail decision uses the unrounded ratio. The printed ratio is rounded to 2 decimals, but truncated when rounding would make a failing 4.4996 read as 4.50.
3. The outputs are plain text with no timestamps, in the key order of your file, written as UTF-8 bytes with `\n` line ends, so the same input gives the same bytes on every machine.

## ⚠️ Limits

- **WCAG 2.x ratios only.** No APCA, no alpha or opacity, no `rgb()` / `hsl()` input. WCAG 2 is known to over-rate some dark-theme pairs; treat a pass as "meets the standard", not "reads well".
- **You declare the pairs.** The tool does not guess which text sits on which background, and it does not know font size or weight. Use `AA-large` yourself where the text is large.
- **The accuracy test is partly circular.** The Decimal check implements the same formula, so it catches float and rounding mistakes in the tool, not mistakes in WCAG itself. The 400 pairs are generated, not taken from real interfaces.
- **One machine.** Timings are from a single desktop CPU; a laptop or CI runner will differ. The 100,000-token case is a synthetic palette, not a real design system.
- **Small scope on purpose.** No Style Dictionary or Figma Tokens format, no SCSS, no CSS `color-scheme`, no token aliases or references (`{color.brand}`).

## 📖 Words used here

- **Design tokens**: the named building blocks of a design (colors, spacing sizes) stored in one file so every place uses the same values.
- **JSON**: a plain-text format for storing named values that people and programs can both read.
- **CSS custom properties (variables)**: named values in a web page's style sheet, like `--dt-ink`, that you reuse everywhere.
- **ESM / ES module**: the modern way to share JavaScript code between files.
- **Python module / dict**: a Python file you can import, and its simple name-to-value table.
- **WCAG**: the Web Content Accessibility Guidelines, the international rules for making sites usable by people with low vision and others.
- **Contrast ratio**: a number for how different two colors are in brightness. Higher means easier to read.
- **AA / AA-large / AAA**: the levels of the rule. AA needs 4.5, AA-large needs 3 (for big or bold text), AAA needs 7.
- **Relative luminance**: how bright a color looks to the human eye, from 0 (black) to 1 (white).
- **Pair (fg / bg)**: one text (foreground) color on one background color.
- **Theme**: a full set of colors, like a light mode and a dark mode.
- **Hex color (`#RRGGBB`) / sRGB**: a way of writing a screen color as red, green and blue amounts. sRGB is the standard screen color space.
- **oklch**: a newer way to describe a color by lightness, color strength (chroma) and hue. **Gamut** is the range of colors a screen can show.
- **Exit code**: a number a program hands back when it ends. 0 means success, 1 here means "at least one pair failed", so a build system can stop.
- **CI runner**: a computer in the cloud that runs your checks automatically on every change.
- **Decimal implementation**: a second, separate calculation using exact decimal math, used to double-check the first.
- **Ground truth / planted problems / false alarm**: the known right answer; mistakes added on purpose to test the tool; and a complaint about something that is actually fine.
- **Median / log-log chart**: the middle result, and a chart where both axes multiply per step so tiny and huge values fit.
- **APCA**: a newer proposed contrast method, not used here.
- **Style Dictionary / Figma Tokens / SCSS**: other tools and formats for design tokens and styles; not supported here.
- **pytest / offline tests / byte-identical output**: automatic checks that need no internet, and the promise that the same input always gives exactly the same files.
- **Dependency**: another program needed in order to run. This tool needs none.

## ⭐ If this helped

A star helps others find it. Issues with a failing palette are welcome.

## 📄 License

MIT, see [LICENSE](LICENSE). Example colors and names (`tidepool`) are made up for this repo.
