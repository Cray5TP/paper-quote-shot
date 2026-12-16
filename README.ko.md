<p align="center"><img src="assets/hero.ko.png" alt="문장을 붙여 넣으면 논문 화면에 밑줄을 그려 줘요. 심어 둔 인용 840개 중 840개를 맞는 문단에서 찾았어요(측정값)." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-338ced?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/tests-24_passing_offline-00a888?style=flat-square" alt="테스트 24개 통과(오프라인)">
  <img src="https://img.shields.io/badge/measured-840%2F840_planted_quotes-e76624?style=flat-square" alt="심어 둔 인용 840개 중 840개">
</p>

<h1 align="center">🔎 훼손한 인용 840개 중 840개를<br>맞는 문단에서 찾아 밑줄을 그어요.</h1>

<h3 align="center">문장과 논문(Europe PMC 오픈액세스 전문 또는 내 PDF)을 주면, 문장을 찾아 빨간 밑줄을 그린 PNG와 확대본을 만드는 명령줄 도구예요.<br>CC BY 논문 두 편에서 뽑은 문장에 줄 끝 하이픈·합자·오타·빠진 낱말을 일부러 넣고 측정했어요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🎯 840/840</h2><b>맞는 문단에서 찾음</b><br><sub>훼손 7종 x 120문장</sub></td>
<td align="center" width="33%"><h2>🚫 1 / 360</h2><b>논문에 없는 문장을 잘못 찾은 횟수</b><br><sub><code>--no-fuzzy</code>로는 360개 중 0개</sub></td>
<td align="center" width="33%"><h2>⏱️ 10 ms</h2><b>문장 하나 찾는 시간</b><br><sub>840개 평균, 문단 37~53개 · 캡처 한 번은 약 1.4초</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="#%EF%B8%8F-한계">⚠️ 한계</a> · <a href="README.md">🇬🇧 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="훼손 종류별 적중률, 오탐, 속도" width="100%"></p>

<p align="center"><img src="assets/flow.gif" alt="PDF에서 복사해 줄 끝 하이픈이 낀 인용을 정리해 논문 글에서 찾고 밑줄을 긋는 과정" width="88%"></p>

## 🙋 처음이라면

보고서, 발표, 블로그에서 논문의 문장을 인용할 때, 그 문장이 원래 자리에 밑줄이 쳐진 채 출처와 함께 보이면 전문적으로 보여요. 이 그림을 손으로 만들려면 화면 캡처와 그림 도구가 필요해요. 게다가 PDF에서 복사한 문장은 논문 본문과 정확히 안 맞는 일이 많아요(줄 끝 하이픈으로 끊긴 단어, "ﬁ" 같은 붙은 글자, 둥근 따옴표). `paper-quote-shot`은 문장과 논문(무료 Europe PMC 데이터베이스 또는 내 PDF)을 받아서, 복사가 조금 지저분해도 문장을 찾고, 빨간 밑줄이 쳐진 그림과 확대본을 저장해 줘요. 논문을 인용하는 학생, 연구자, 글 쓰는 사람에게 맞아요. 대표 숫자 "840 / 840"은 인용문 840개를 일부러 망가뜨려 시험했는데 모두 올바른 문단에서 찾았다는 뜻이에요.

### 📖 용어 풀이

- **CLI**: 클릭 대신 명령을 입력해서 쓰는 프로그램이에요.
- **Europe PMC / PMID**: 생의학 논문을 모은 유럽의 무료 데이터베이스예요. PMID는 거기서 논문 하나를 가리키는 번호예요.
- **오픈 액세스 / CC BY**: 누구나 공짜로 읽을 수 있는 논문이에요. CC BY는 저자를 밝히면 다시 써도 된다는 라이선스예요.
- **전문 / 초록**: 논문 전체, 또는 짧은 요약만이에요.
- **PDF 텍스트 레이어**: PDF 안에 숨어 있는 선택 가능한 글자예요. 이게 없는 스캔 PDF는 검색할 수 없어요.
- **합자(`ﬁ`) / 소프트 하이픈**: 두 글자가 한 기호로 붙은 것, 그리고 레이아웃이 끼워 넣는 눈에 안 보이는 하이픈이에요. 둘 다 글자 단순 비교를 망쳐요.
- **접기(fold) / NFKC**: 이런 차이를 없애 두 글을 비교할 수 있게 하는 거예요(합자 풀기, 소문자로 바꾸기, 공백과 하이픈 지우기).
- **정확 / 느슨 / 퍼지 일치**: 정확은 똑같은 글을 찾아요. 느슨은 문장부호와 따옴표 모양도 무시해요. 퍼지는 오타나 빠진 단어도 봐줘요(그래도 글자의 90% 이상이 맞아야 해요).
- **심은 인용문 / 변형 / 손상 종류**: 오타, 빠진 단어, 줄 끝 하이픈처럼 일부러 망가뜨린 시험 문장이에요. 그래도 찾는지 보려는 거예요.
- **잘못된 일치(false match)**: 진짜 인용이 아닌 곳에 밑줄을 긋는 거예요. 퍼지 일치를 켰을 때 360개 중 1개 일어났어요.
- **`--no-fuzzy`**: 퍼지 일치를 끄는 엄격 모드예요.
- **헤드리스 Chromium / Playwright**: 창 없이 코드로 조종하는 웹 브라우저예요. 쪽 그림을 그려 줘요.
- **pdfium / 글리프 상자**: PDF를 읽는 라이브러리, 그리고 글자마다 둘러싼 사각형이에요. 이 위에 밑줄을 그려요.
- **다시 조판(re-typeset)**: 글자만 가지고 쪽을 다시 짠 거라서, 학술지의 쪽과 똑같아 보이지는 않아요.
- **캐시**: 이전에 받은 걸 저장해 두어 다시 받지 않게 하는 복사본이에요.
- **종료 코드**: 명령이 끝날 때 돌려주는 작은 숫자예요. 여기서 0은 찾음, 1은 못 찾음이나 오류예요.
- **ms / 평균 / 시드 / `difflib`**: 1000분의 1초, 평균, 무작위 추출을 반복할 수 있게 하는 고정 숫자, 파이썬에 들어 있는 글 비교 도구예요.
- **pip / pytest**: 파이썬 설치 도구, 그리고 자동 검사 실행 도구예요.

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="Before and after" width="100%"></p>

왼쪽은 번들된 CC BY 논문으로 만든 PDF 1쪽, 오른쪽은 그 안의 문장으로 `paper-quote-shot pdf`를 돌린 실제 결과(다시 조판하고 빨간 밑줄)예요. `python analysis/before_after.py`로 다시 만들 수 있어요.

## 🤔 왜 만들었나요

논문 문장을 인용할 때 문장이 있는 쪽, 밑줄, 확대한 그림, 출처를 깔끔하게 한 장으로 보여 주고 싶을 때가 있어요. 손으로 하면 스크린샷을 찍고 그림 도구로 밑줄을 그려야 해요. 출판사 페이지는 자동 접속을 막는 경우가 많고, PDF에서 복사한 문장은 줄 끝 하이픈·`ﬁ` 합자·둥근 따옴표 때문에 본문과 글자가 달라요.

`paper-quote-shot`은 한 줄 명령으로 이걸 하고, 출판사 사이트에는 접속하지 않아요.

| 입력 | 쓰는 것 | 결과 |
|---|---|---|
| `epmc <PMID>` | [Europe PMC REST API](https://europepmc.org/RestfulWebService)의 초록 + 오픈액세스 전문(캐시, 초당 1회 이하) | 문단(앞뒤 문단 포함)을 헤드리스 Chromium으로 다시 그린 그림. 제목·저널·**Europe PMC가 알려 준 라이선스와 출처 문구를 그림에 함께 인쇄** |
| `pdf <파일>` | 사용해도 되는 PDF의 글자층(pdfium) | 실제 쪽을 2배로 그리고 글자 상자 위에 표시 |

둘 다 `<이름>.png`와 `<이름>-zoom.png`를 써요.

<p align="center"><img src="assets/example.png" alt="CC BY 논문에서 문장에 빨간 밑줄을 그은 예시" width="62%"> <img src="assets/example-zoom.png" alt="확대본" width="36%"></p>

<p align="center"><sub>PMID 36142636(CC BY, Pop 외 2022, Int J Mol Sci)의 실제 결과예요. 화면은 저널 원본 레이아웃이 아니라 Europe PMC 글자로 다시 그린 거예요.</sub></p>

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="정확 일치와 퍼지 일치 캡처 두 번, 테스트 24개 통과" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/paper-quote-shot && cd paper-quote-shot
pip install .                 # pillow, playwright, pypdfium2
playwright install chromium   # 화면을 그릴 때 써요

paper-quote-shot epmc 36142636 "Recently, the association between 25(OH)D deficiency and the progression of fibrosis in CLD was confirmed" -o out
paper-quote-shot pdf my-paper.pdf "찾을 문장" -o out --mark both
```

옵션: `--mark underline|box|both`(기본 밑줄), `--no-fuzzy`(정확·느슨 일치만), `--cache-dir`(Europe PMC 응답 캐시, 기본 `.cache/paper-quote-shot` 또는 환경변수 `PAPER_QUOTE_SHOT_CACHE`). 종료 코드 0은 찾음, 1은 못 찾음 또는 오류예요. 파이썬에서는 `paper_quote_shot.shot.capture_epmc(pmid, quote, out_dir)`와 `capture_pdf(path, quote, out_dir)`를 쓰면 `Capture`(경로, 일치 방식, 표시한 글, 논문 정보)를 돌려줘요.

## 📊 결과

<table align="center">
<tr>
<td align="center" width="50%"><img src="assets/fig1.ko.png" alt="그림 1 훼손 종류별 적중률"><br><sub><b>그림 1</b> 종류마다 120문장(논문당 60). 840개 모두 맞는 문단에서 찾았고, 617개는 정확·느슨 규칙, 223개는 퍼지로 찾았어요.</sub></td>
<td align="center" width="50%"><img src="assets/fig2.ko.png" alt="그림 2 오탐"><br><sub><b>그림 2</b> 논문에 없는 문장 360개: 퍼지를 켜면 1개 잘못 찾았고, <code>--no-fuzzy</code>에서는 0개예요.</sub></td>
</tr>
<tr>
<td align="center"><img src="assets/fig3.ko.png" alt="그림 3 PDF 적중률"><br><sub><b>그림 3</b> 논문 글로 만든 13쪽 PDF: 훼손 종류마다 39/40. 못 찾은 1개는 쪽이 넘어가며 갈라진 문장이에요.</sub></td>
<td align="center"><img src="assets/fig4.ko.png" alt="그림 4 시간"><br><sub><b>그림 4</b> 문장 찾기는 평균 10.4 ms, 캡처 한 번은 Europe PMC(캐시) 1.4초, PDF 0.1초예요.</sub></td>
</tr>
</table>

측정 방법: `python analysis/bench.py`(원본 숫자는 `analysis/results.json`), Windows 11, AMD64 Family 25(Zen 4) CPU, Python 3.12.8, Playwright 1.64.1, Pillow 13.0.0, pypdfium2 5.15.1, 2026-12-14. 60~300자 문장을 고정 시드로 동봉한 CC BY 논문 두 편([CREDITS.md](CREDITS.md))에서 뽑았고, "맞는 문단"은 그 문장이 나온 문단에서 찾았다는 뜻이에요. 표시한 구간 자체는 퍼지에서 더 약해요. 오타 두 개는 120개 중 111개, 낱말 하나 빠짐은 120개 중 93개가 실제 문장과 90% 이상 겹쳤어요. 제가 직접 훼손한 문장이라서, 규칙이 동작한다는 증거이지 실제 사용자 붙여넣기의 성능은 아니에요.

**숫자 읽는 법.** 올바른 문단에서 찾은 수는 840 / 840에 가까울수록 좋아요. 못 찾으면 밑줄이 없거나 엉뚱한 곳에 그어져요. 논문에 없는 인용문의 잘못된 일치는 0이 좋은 값이에요. 없는 문장에 밑줄을 그으면 오해를 부르기 때문이에요. 그래서 퍼지 일치가 나오면 경고를 출력하고, `--no-fuzzy` 옵션도 있어요. 표시 구간 겹침(오타 120개 중 111개, 단어 빠짐 120개 중 93개)은 밑줄이 진짜 문장을 얼마나 정확히 덮는지 알려 줘요. 퍼지 일치는 문단 단위 성공률보다 낮은 게 정상이라서 그림을 한 번 보는 게 좋아요. 시간은 인용문을 찾는 데 약 10 ms면 즉시예요. 전체 캡처의 1.4초는 대부분 그림을 그리는 시간이에요.

## ⚙️ 동작 방식

1. 인용문과 본문을 **정규화**해요: NFKC(`ﬁ`→`fi`), 소문자, 공백 제거, 소프트 하이픈과 줄 끝 하이픈 제거.
2. **exact**: 정규화한 글에서 부분 문자열 검색. **loose**: 글자와 숫자만 남겨서 다시 검색(따옴표·대시·문장부호 차이). **fuzzy**: 인용문의 짧은 조각들이 정렬 위치에 투표하고, `difflib`가 4글자 이상 이어진 구간으로 90% 이상 맞춰야 해요. 모든 문단에 걸쳐 exact, loose, fuzzy 순으로 우선하므로 퍼지가 정확 일치를 가리지 않아요.
3. 일치 위치를 원문 글자 위치로 되돌려서, 표시가 인용한 낱말만 줄마다 덮어요.
4. Europe PMC: 초록 먼저, 없으면 오픈액세스 전문(참고문헌 번호 제거). 응답은 디스크에 캐시하고, 요청은 1초 이상 간격에 `paper-quote-shot/<버전> (+저장소 주소)` 사용자 에이전트를 달아요. PDF: 일치 구간의 pdfium 글자 상자를 그려 놓은 쪽 위에 그려요.

테스트(`python -m pytest`, 24개, 오프라인)는 `tests/fixtures/`의 CC BY 논문 두 편에서 기록한 Europe PMC 응답과 테스트가 직접 만드는 PDF를 써요. 네트워크도, 저작권 있는 PDF도 쓰지 않아요.

## ⚠️ 한계

- 인용문은 **한 문단**(Europe PMC) 또는 **한 쪽**(PDF) 안에 있어야 해요. 문단·쪽을 넘나드는 문장은 못 찾아요(제 PDF 시험에서 40개 중 1개).
- Europe PMC는 **오픈액세스** 논문만 전문이 있어요. 아니면 초록에서만 찾아요. 글자층이 없는 스캔 PDF는 거절해요.
- Europe PMC 그림은 다시 그린 화면이라 **저널 원본 레이아웃이 아니에요**. 다시 공개하기 전에 그림에 찍힌 라이선스를 확인하세요. Europe PMC가 알려 준 값일 뿐이고, 크리에이티브 커먼즈가 아니면 경고를 출력해요. PDF 캡처는 넣어 준 PDF 그대로라서 권리는 직접 확인해야 해요.
- 퍼지는 틀릴 수 있어요. 이번 측정에서 근접 오답 360개 중 1개를 잘못 찾았고, 퍼지로 찾으면 경고를 출력하니 밑줄을 확인하세요. 엄격하게 쓰려면 `--no-fuzzy`예요.
- 시험 규모가 작아요: 논문 2편, 영어, 생의학 글, 제가 만든 훼손. 표·그림·수식은 검색하지 않아요. 같은 PMID를 같은 폴더에 두 번 캡처하면 덮어써요.
- 시간은 한 대의 PC 기준이에요. 다른 작업이 CPU를 쓰던 이전 실행에서는 캐시 캡처가 1.4초 대신 평균 5.0초였어요. 캐시 없는 첫 캡처는 네트워크에 좌우돼요(여기서 한 번 29.6초, 요청 2회).
- 우에서 좌로 쓰는 글이나 비라틴 PDF는 시험하지 않았어요.

## ⭐ 도움이 됐다면

별을 눌러 주면 다른 사람이 찾기 쉬워져요. 안 맞는 논문이 있으면 이슈로 알려 주세요(PDF 말고 PMID와 인용문을 보내 주세요).

## 📄 라이선스

[MIT](LICENSE) © Cray5TP. 동봉한 시험 데이터는 CC BY 논문 두 편이에요. [CREDITS.md](CREDITS.md)를 보세요.
