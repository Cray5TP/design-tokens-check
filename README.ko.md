<p align="center"><img src="assets/hero.ko.png" alt="팔레트가 WCAG를 못 넘는지 빌드할 때 알려줘요. 기준 미달 257쌍 중 257쌍을 잡았어요 (측정값)." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-21_passing-00a888?style=flat-square" alt="테스트 21개 통과">
  <img src="https://img.shields.io/badge/dependencies-none-e76624?style=flat-square" alt="의존성 없음">
</p>

<h1 align="center">🎯 기준 미달 색 조합 257쌍을 전부 잡고,<br>오탐은 0개예요.</h1>

<h3 align="center"><code>tokens.json</code> 하나를 넣으면 CSS 변수, ESM, Python 파일과 쌍별 WCAG 대비 보고서가 나오고, 기준을 못 넘는 쌍이 있으면 종료 코드 1로 끝나요.<br>생성한 400쌍을 별도 Decimal 구현과 비교해서 쟀어요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🎯 257/257</h2><b>AA 미달 쌍을 모두 잡음</b><br><sub>놓침 0, 오탐 0, 4.5 선에서 0.2 이내인 쌍 97개 포함</sub></td>
<td align="center" width="33%"><h2>⚡ 96 ms</h2><b>색 토큰 10,000개 빌드</b><br><sub>파싱 + 대비 검사 5,000쌍 + 출력 4개</sub></td>
<td align="center" width="33%"><h2>🚨 13 / 18</h2><b>초안 팔레트에서 실패한 쌍</b><br><sub>일부러 문제를 넣은 예제, 종료 코드 1</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="#%EF%B8%8F-한계">⚠️ 한계</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="초안 팔레트의 대비 행렬: 18쌍 중 13쌍 실패" width="100%"></p>

## 🌱 처음이라면

웹사이트와 앱은 색을 목록("디자인 토큰" 파일)으로 관리해요. 흰 바탕에 연한 회색 글씨는 멋있어 보여도 읽기 힘든 사람이 많은데, 누가 불평하기 전에는 아무도 몰라요. design-tokens-check는 색 목록을 읽어서 웹과 파이썬 코드가 쓰는 형식으로 내보내고, 글자색과 배경색의 모든 짝이 국제 접근성 규칙(WCAG)을 지키는지 검사해요. 읽기 어려운 짝이 있으면 실패한 테스트처럼 검사가 실패해서 배포 전에 잡혀요. 색 팔레트를 관리하는 디자이너와 개발자에게 맞아요. **257 / 257**은 테스트용 400쌍 중 정말 대비가 낮은 257쌍을 모두 잡았고 다른 것은 하나도 잘못 잡지 않았다는 뜻이에요.

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="전후 비교" width="100%"></p>

`examples/tidepool-bad.json`의 글자·배경 색 18쌍을 색 견본으로 본 모습(왼쪽)과 검사기가 쌍마다 대비비와 판정을 붙인 모습(오른쪽)이에요. 13쌍이 WCAG 단계에 못 미쳐요. `python analysis/before_after.py`로 다시 만들어요.

## 🤔 왜 만들었나요

디자인 토큰은 보통 JSON 파일에 두고 CSS, JS, Python으로 손이나 빌드 스크립트로 옮겨요. 그런데 보조 글자색이 배경 위에서 읽히는지는 사용자가 불평하기 전까지 아무도 확인하지 않아요. `design-tokens-check`는 의존성 없는 파일 하나로 두 가지를 한 번에 해요. 출력 파일을 쓰고, 선언한 글자/배경 쌍의 대비를 검사해서 대비가 낮은 팔레트는 빌드를 실패시켜요.

| 나오는 것 | 파일 | 설명 |
|---|---|---|
| CSS 사용자 정의 속성 | `tokens.css` | 테마마다 블록 하나, `[data-theme="dark"]` 형식이고 첫 테마는 `:root`도 겸해요 |
| ES 모듈 | `tokens.mjs` | `import tokens, { themes, scale } from "./tokens.mjs"` |
| Python 모듈 | `tokens.py` | `THEMES`, `SCALE`, 일반 dict이고 import가 없어요 |
| 대비 보고서 | `contrast.json` + 터미널 표 | 쌍별 비율, AA / AA-large / AAA, 요구 수준, pass 또는 FAIL |

색은 `#RGB`, `#RRGGBB`, `oklch(L C h)`를 쓸 수 있어요. oklch는 sRGB hex로 바꾸고, 색 영역을 벗어나면 명도는 두고 채도만 줄여요.

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="초안 팔레트(실패 13개)와 통과하는 팔레트에 design-tokens-check를 돌리는 화면" width="88%"></p>

```sh
pip install git+https://github.com/Cray5TP/design-tokens-check
design-tokens-check examples/tidepool-bad.json          # 표 출력, 종료 코드 1
design-tokens-check examples/tidepool.json -o dist      # tokens.css, tokens.mjs, tokens.py, contrast.json도 씀
```

설치 없이도 파일 하나라서 `python design_tokens_check.py tokens.json`으로 돌릴 수 있어요. 옵션: `--prefix brand`는 `--dt-`를 `--brand-`로 바꾸고, `--json`은 보고서를 JSON으로 출력해요. 종료 코드: 0은 전부 통과, 1은 실패한 쌍이 있음, 2는 입력 오류예요.

라이브러리로 쓸 때는 다음과 같아요.

```python
from design_tokens_check import load, build

rows, files = build(load("tokens.json"), out_dir="dist")   # out_dir=None이면 텍스트만 돌려줘요
failed = [r for r in rows if not r["ok"]]                   # r["ratio"], r["required"], r["AA"], r["AAA"] ...
```

`tokens.json` 예시는 [README.md](README.md#-install)에 있고, 전체 예제는 [examples/tidepool.json](examples/tidepool.json)이에요. `level`은 `AA`(4.5, 기본값), `AA-large`(3.0), `AAA`(7.0), `AAA-large`(4.5) 중 하나이고, 다른 기준은 `"min": 3`처럼 적어요. `"theme": "dark"`를 넣으면 그 테마에서만 검사해요.

## 📊 결과

모든 숫자는 `python analysis/bench.py`로 쟀고 원본은 [analysis/results.json](analysis/results.json)에 있어요. 2026-12-14에 AMD64 Family 25 CPU, Python 3.12.8, Windows 11에서 돌렸어요. 시간은 5회 중앙값(예제 팔레트는 200회)이에요.

- **257 / 257.** 글자/배경 400쌍을 만들었어요. 밝고 어두운 배경에 색조를 조금 섞고, 글자색은 정한 비율에 맞춰 만들었어요(확실한 실패 200쌍, 4.3~4.7을 겨냥한 경계 100쌍, 확실한 통과 100쌍). 정답은 `analysis/bench.py` 안의 별도 Decimal WCAG 구현으로 구했어요. 4.5 미만이 257쌍이고, 도구가 257쌍을 모두 잡았고 다른 쌍은 건드리지 않았어요. 두 구현의 비율 차이는 최대 4e-15예요.
- **무시해도 될 만큼 빨라요.** 토큰 100개 1 ms, 1,000개 8 ms, 10,000개 96 ms, 100,000개 1.1초예요. 예제 팔레트(테마 2개, 18쌍)는 0.41 ms에 빌드돼요.
- **나쁜 팔레트는 바로 드러나요.** `examples/tidepool-bad.json`은 18쌍 중 13쌍이 실패하고, 짝이 되는 `examples/tidepool.json`은 실패가 0개예요. AA를 통과한 쌍은 18개 대 5개예요.

<table><tr>
<td width="50%"><img src="assets/fig1-build-time.ko.png" alt="그림 1 빌드 시간"><br><sub><b>그림 1</b> 색 토큰 수별 빌드 시간(양대수): 1 ms에서 1.1초.</sub></td>
<td width="50%"><img src="assets/fig2-planted.ko.png" alt="그림 2 심어 둔 실패"><br><sub><b>그림 2</b> 비율 순으로 정렬한 400쌍: 257쌍 표시, 143쌍 통과, 오판 0.</sub></td>
</tr><tr>
<td><img src="assets/fig3-sizes.ko.png" alt="그림 3 출력 크기"><br><sub><b>그림 3</b> 테마 2개 예제의 출력 크기: CSS 822 B, ESM 938 B, Python 832 B, 보고서 4.9 KB.</sub></td>
<td><img src="assets/fig4-levels.ko.png" alt="그림 4 수준별 통과"><br><sub><b>그림 4</b> AA-large, AA, AAA를 통과한 쌍(18쌍 중): 통과 팔레트 대 초안.</sub></td>
</tr></table>

**좋은 값과 나쁜 값:** 대비 비율은 1(같은 색, 안 보임)에서 21(흰 바탕에 검은 글씨)까지예요. 보통 글씨는 4.5 이상(AA 단계)이어야 하고, 7(AAA)이면 더 좋고, 큰 글씨는 3이어도 돼요. 그래서 비율은 높을수록 좋고, 요구 단계보다 낮으면 FAIL이에요. 벤치마크에서는 "놓친 수"와 "잘못된 경보"가 둘 다 0이어야 해요. 속도는 낮을수록 좋고, 색 1만 개에 96 ms면 실제 팔레트에는 차고 넘쳐요.

테스트는 `python -m pytest`로 돌려요(21개, 오프라인, 0.2초). 공개된 WCAG 기준값과 대비 계산(흰 바탕의 `#777`은 4.48, `#767676`은 4.54, 흰색 위 검정은 21), 실패 쌍 감지, 반올림이 아닌 정확한 비율로 4.5를 판정하는지, CSS / Python / ESM 출력을 다시 읽어 입력 색과 같은지(Node가 있으면 ESM도 실제로 import), 반복 빌드 결과가 바이트 단위로 같은지를 확인해요.

## ⚙️ 동작 방식

1. 모든 색을 `#RRGGBB`로 바꿔요. 이름은 소문자, 숫자, `-`, `_`만 허용해서 CSS 변수 이름으로 안전해요.
2. 선언한 쌍과 테마마다 WCAG 2.x 상대 휘도로 `(L1 + 0.05) / (L2 + 0.05)`를 계산해요. 통과 여부는 반올림 전 값으로 정하고, 출력은 소수 둘째 자리까지 보여 줘요. 반올림하면 4.4996이 4.50처럼 보이는 경우에는 내림해서 보여 줘요.
3. 출력은 시각 정보 없이 파일에 적힌 키 순서대로 쓰고, UTF-8 바이트와 `\n` 줄바꿈으로 저장해서 같은 입력이면 어느 PC에서나 같은 바이트가 나와요.

## ⚠️ 한계

- **WCAG 2.x 비율만 지원해요.** APCA, 투명도, `rgb()` / `hsl()` 입력은 없어요. WCAG 2는 어두운 테마에서 일부 조합을 후하게 평가하는 것으로 알려져 있어서, 통과는 "기준을 만족한다"는 뜻이지 "잘 읽힌다"는 뜻은 아니에요.
- **쌍은 직접 선언해야 해요.** 어떤 글자가 어떤 배경 위에 놓이는지는 추측하지 않고, 글자 크기와 굵기도 몰라요. 큰 글자에는 직접 `AA-large`를 쓰세요.
- **정확도 시험에는 순환 부분이 있어요.** Decimal 검사도 같은 공식을 구현한 것이라 도구의 부동소수점·반올림 실수는 잡지만 WCAG 공식 자체의 문제는 잡지 못해요. 400쌍은 실제 화면이 아니라 생성한 값이에요.
- **한 대의 PC에서만 쟀어요.** 시간은 데스크톱 CPU 하나의 값이라 노트북이나 CI에서는 달라요. 100,000개 사례는 실제 디자인 시스템이 아니라 합성 팔레트예요.
- **일부러 범위를 작게 잡았어요.** Style Dictionary·Figma Tokens 형식, SCSS, CSS `color-scheme`, 토큰 참조(`{color.brand}`)는 없어요.

## 📖 용어 풀이

- **디자인 토큰**: 색, 간격 크기 같은 디자인 재료에 이름을 붙여 파일 하나에 모아 두고, 모든 곳이 같은 값을 쓰게 하는 거예요.
- **JSON**: 이름과 값을 글자로 적는 형식이에요. 사람과 프로그램 모두 읽을 수 있어요.
- **CSS 사용자 지정 속성(변수)**: `--dt-ink`처럼 웹 페이지 스타일에서 이름을 붙여 여기저기 다시 쓰는 값이에요.
- **ESM / ES 모듈**: 자바스크립트 코드를 파일끼리 나눠 쓰는 요즘 방식이에요.
- **파이썬 모듈 / dict**: 불러다 쓸 수 있는 파이썬 파일과, 이름과 값을 짝지은 간단한 표예요.
- **WCAG**: 시력이 낮은 사람 등도 사이트를 쓸 수 있게 하는 국제 접근성 지침이에요.
- **대비 비율(contrast ratio)**: 두 색의 밝기 차이를 나타낸 숫자예요. 높을수록 읽기 쉬워요.
- **AA / AA-large / AAA**: 규칙의 단계예요. AA는 4.5, AA-large는 3(크거나 굵은 글씨), AAA는 7이 필요해요.
- **상대 휘도**: 사람 눈에 색이 얼마나 밝게 보이는지를 0(검정)에서 1(흰색)로 나타낸 값이에요.
- **짝(fg / bg)**: 글자색(전경) 하나와 배경색 하나의 조합이에요.
- **테마**: 라이트 모드, 다크 모드처럼 색을 한 벌로 묶은 거예요.
- **16진수 색(`#RRGGBB`) / sRGB**: 화면 색을 빨강·초록·파랑의 양으로 적는 방법이에요. sRGB는 표준 화면 색 범위예요.
- **oklch**: 색을 밝기, 선명도(chroma), 색상(hue)으로 나타내는 비교적 새로운 방법이에요. **색역(gamut)**은 화면이 보여 줄 수 있는 색의 범위예요.
- **종료 코드**: 프로그램이 끝날 때 돌려주는 숫자예요. 0은 성공이고, 여기서 1은 "실패한 짝이 있다"는 뜻이라 빌드 시스템이 멈출 수 있어요.
- **CI 러너**: 변경이 생길 때마다 검사를 자동으로 돌려 주는 클라우드 컴퓨터예요.
- **Decimal 구현**: 첫 계산을 다시 확인하려고 정확한 십진 계산으로 따로 만든 두 번째 계산이에요.
- **정답 / 심어 둔 문제 / 잘못된 경보**: 이미 아는 올바른 답, 도구를 시험하려고 일부러 넣은 실수, 그리고 멀쩡한 것을 문제라고 하는 경우예요.
- **중앙값 / 로그-로그 그래프**: 가운데 값, 그리고 두 축이 한 칸마다 곱해지는 그래프예요. 아주 작은 값과 큰 값을 함께 담아요.
- **APCA**: 새로 제안된 다른 대비 계산법이에요. 여기서는 쓰지 않아요.
- **Style Dictionary / Figma Tokens / SCSS**: 디자인 토큰이나 스타일을 다루는 다른 도구와 형식이에요. 여기서는 지원하지 않아요.
- **pytest / 오프라인 테스트 / 바이트까지 같은 출력**: 인터넷 없이 도는 자동 점검, 그리고 같은 입력이면 늘 완전히 같은 파일이 나온다는 약속이에요.
- **의존성**: 돌리려면 따로 설치해야 하는 다른 프로그램이에요. 이 도구는 필요 없어요.

## ⭐ 도움이 됐다면

별을 눌러 주시면 다른 사람이 찾기 쉬워져요. 실패하는 팔레트를 이슈로 올려 주셔도 좋아요.

## 📄 라이선스

MIT, [LICENSE](LICENSE)를 보세요. 예제 색과 이름(`tidepool`)은 이 저장소를 위해 지어낸 값이에요.
