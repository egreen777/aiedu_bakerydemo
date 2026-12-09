# 전후 비교 보고 — 완료 조건 확인 (2026-12-09)

**결론: 완료 조건 다섯 중 둘(판, 데이터)은 충족했다. 나머지 셋은 아직이다.**
- 기능 중심 테스트: 8개 중 검색 1개가 실패한다
- 화면: 검색 두 줄(`bread`, `soda`)이 원본과 다르다
- 커밋: 올린 결과가 아직 커밋되지 않았다

이 보고는 확인만 했다. 앱 코드, 테스트, DB는 고치지 않았다.

> **보고 뒤 달라진 점 (2026-12-09)**
> - 사람이 P8 결정(A)에 따라 `tests/golden/search.json`에서 `bread`의 Bagel과 `soda`의 Bammy를 뺐다. `notes/keep.md` 5절도 5건 · 3건으로 고쳤다.
> - 그 뒤 `.venv312/bin/python -W ignore manage.py test tests --testrunner=tests.runner.CopyDBRunner` → `Ran 8 tests in 1.583s` · `OK`
> - 남은 미충족은 커밋뿐이다. 아래 본문은 고치기 전의 확인 기록이다.

## 읽기 전에
- **원본 기록:** 요청에 적힌 `tests/expected/`는 저장소에 없다(`ls tests/expected` → `No such file or directory`). 그래서 베이스라인(`baseline-upgrade` = `ee9955d`)에 커밋된 `tests/golden/`을 원본 기록으로 썼다. 이 기록은 레거시(`.venv`, Wagtail 2.16)가 실제로 낸 출력이다.
- **판단 기록:** `notes/decisions.md`도 없다. 대신 `notes/problems.md` 「P8」 「원인 분석 추천안」에 적힌 결정(2026-12-09, A: 검색은 고치지 않는다)을 썼다.
- **표기:**
  - **유저 영향** 칸: 「있음」은 유저가 보는 결과가 달라진 것, 「없음」은 화면 밖의 차이다.
  - 근거의 **[비교]**: 아래 「근거 명령」 ③의 출력에서 그 줄을 뜻한다. ③은 지금 사이트(`.venv312`, 실제 DB의 복사본)에서 기능 테스트와 같은 방법으로 값을 뽑아 `tests/golden/`과 줄마다 견준 것이다.

## 1. 판

| 항목 | 원본 | 지금 | 결과 | 근거 |
|---|---|---|---|---|
| Python | 3.10.22 | 3.12.16 | 목표 충족 | ① 출력 `3.10.22 4.0.10 2.16.3` / `3.12.16 6.0.11 8.1.1` |
| Django | 4.0.10 | 6.0.11 | 목표 충족 | ① |
| Wagtail | 2.16.3 | 8.1.1 | 목표 충족 | ① |
| `manage.py check` | (해당 없음) | `ERRORS` 없음. 경고 1개(`wagtailadmin.W003`: `WAGTAILADMIN_BASE_URL` 없음) | 충족 | ② `System check identified 1 issue (0 silenced).` |
| 적용 안 된 마이그레이션 | (해당 없음) | 0개 | 충족 | ② `showmigrations`에서 `[ ]` 줄 수 `0` |
| 모델과 마이그레이션 | (해당 없음) | 맞음 | 충족 | ② `No changes detected` |
| 원본 가상환경 `.venv` | 설치 목록 37줄 | 같음 | 그대로 | ⑤ `wc -l` → `37`, `diff data/freeze-2.16.txt …` → `freeze-same` |

- W003은 경고다. 관리자 알림 메일 안의 링크에만 영향이 있고 유저 화면과는 무관하다(gap R8). 범위 밖으로 정해 두었다(`harness/CONTRACT.md` 「고치지 않을 파일」).

## 2. 기능 중심 테스트

| 항목 | 원본(베이스라인) | 지금 | 결과 | 근거 |
|---|---|---|---|---|
| 테스트 수 | 8 | 8 | 줄지 않음 | ④ `git show baseline-upgrade:tests/test_features.py \| grep -c "    def test_"` → `8`, 지금 파일 → `8`, 실행 → `Found 8 test(s).` |
| 건너뛴 테스트 | 0 | 0 | 없음 | ④ `-v 2` 출력에 `skipped` 없음, `tests/*.py`에 `skip` 없음 |
| 테스트와 기대값 변경 | — | 없음 | 그대로 | ④ `git diff --stat baseline-upgrade -- tests/`와 `git status --short tests/` 모두 출력 없음 |
| 결과 | 레거시에서 `Ran 8 tests` `OK` (기준점 커밋 때 확인) | `Ran 8 tests in 1.784s` / `FAILED (failures=1)` | **미충족** | ④ |

기능별 결과(④ `-v 2` 출력):

| 기능 | 지금 |
|---|---|
| 메뉴 | ok |
| 블로그 | ok |
| 빵 | ok |
| 매장 | ok |
| **검색** | **FAIL** |
| 문의 | ok |
| 외부 연동 API | ok |
| 데이터 | ok |

- 레거시로는 지금 테스트를 다시 돌릴 수 없다. 실제 DB가 이미 새 판 구조이고, 코드도 새 판용으로 바뀌었기 때문이다. ⑥ `.venv/bin/python manage.py check` → `ModuleNotFoundError: No module named 'wagtail.admin.panels'`. 원본 쪽 값은 `tests/golden/`의 기록이다.

## 3. 화면 — `notes/keep.md` 줄마다

| 절 | keep.md 줄 | 원본 | 지금 | 결과 | 유저 영향 | 근거 |
|---|---|---|---|---|---|---|
| 1 메뉴 | 위 메뉴 6개와 순서 | Breads · Locations · Blog · Gallery · Contact Us · About (주소 포함) | 같음. 200을 낸 30곳 모두 같은 메뉴 | 같음 | — | [비교] 1-1, 1-1b |
| 1 메뉴 | 모든 화면에 로고가 있고 `/`로 감 | 200 화면 30곳 중 30곳 | 30곳 중 30곳 | 같음 | — | [비교] 1-2 |
| 1 메뉴 | 홈에서 닿는 38곳의 응답 코드 | 38곳 = 200 30곳, 301 8곳 | 같음. 화면별 코드도 모두 같음 | 같음 | — | [비교] 1-3, 1-3b |
| 1 메뉴 | 좁은 화면 ☰ 메뉴 (5개 화면) | `ok` 20줄 (기준점 때 확인) | `ok` 20줄, `exit=0` | 같음 | — | ⑦ (아래 주의 참고) |
| 2 블로그 | 글 6개의 순서 | The Great Icelandic Baking Show → … → Tracking Wild Yeast | 같음 | 같음 | — | [비교] 2-1 |
| 2 블로그 | 태그를 누르면 그 태그의 글만 남음 | 태그 8개. fermentation → Tracking Wild Yeast, The Great Icelandic Baking Show (301 한 번) | 같음. 태그 8개 모두 이름·글·리다이렉트가 같음 | 같음 | — | [비교] 2-2, 2-2a, 2-2b |
| 3 빵 | 목록 11개, 제목·Origin·Type | 11개. Anadama: Origin United States (New England), Type Yeast bread | 같음. 11개 모두 같음 | 같음 | — | [비교] 3-1, 3-1a, 3-1b |
| 3 빵 | `?page=2`, `?page=x`도 같은 목록 | 둘 다 1쪽과 같음 | 둘 다 1쪽과 같음 | 같음 | — | [비교] 3-2 |
| 3 빵 | 상세 11곳의 Origin·Type이 목록과 같음 | 11곳 | 11곳, 모두 같음 | 같음 | — | [비교] 3-3 |
| 4 매장 | 매장 6곳의 순서 | akranes · new-york · hofn · reykjavik · wellington · london | 같음 | 같음 | — | [비교] 4-1 |
| 4 매장 | 요일별 영업시간, 휴무일은 "Closed" | "Closed" 8칸 | "Closed" 8칸. 6곳 모두 영업시간이 같음 | 같음 | — | [비교] 4-2 |
| 4 매장 | 기준 시각 5개의 상태 문구 (화요일 버그 포함) | 월 10시 6곳 open, **화 10시 6곳 closed(버그)**, 토 12시 1곳만 closed, 일 10시 london만 open, 월 23시 모두 closed | 같음 | 같음 | — | [비교] 4-3 다섯 줄 |
| 5 검색 | `bread` | 6건: Bagel · Black bread · 블로그 글 4개 | **5건: Bagel이 빠짐** | **다름** | **있음**: 결과 목록에서 빵 한 개가 사라짐 | [비교] 5-1 `'bread'` |
| 5 검색 | `soda` | 4건: Bammy · 블로그 글 3개 | **3건: Bammy가 빠짐** | **다름** | **있음**: 결과 목록에서 빵 한 개가 사라짐 | [비교] 5-1 `'soda'` |
| 5 검색 | `Iceland` | 7건 (매장 6 · 블로그 1) | 같음 | 같음 | — | [비교] 5-1 |
| 5 검색 | `yeast` | 1건 | 같음 | 같음 | — | [비교] 5-1 |
| 5 검색 | `baguette` | 1건 ("Bread Baguette", 콜론 없는 원본 표기 그대로) | 같음 | 같음 | — | [비교] 5-1 |
| 5 검색 | `London`, `xyzzy` | 0건, "No results found" | 같음 | 같음 | — | [비교] 5-1 |
| 5 검색 | 빈 검색어 | 0건, "You didn’t search for anything!" | 같음 | 같음 | — | [비교] 5-1 |
| 6 문의 | 폼 필드 5개와 Purpose 드롭다운 | subject · your_name · your_email · purpose · body. 드롭다운 설정값 "Comment, Question, Feedback" | 필드 같음. 드롭다운 항목 Comment · Question · Feedback | 같음 | — | [비교] 6-1, ⑧ |
| 6 문의 | 감사 문구 | "Thanks! We've received your message and will get back to you shortly." | 같음 | 같음 | — | [비교] 6-2 |
| 6 문의 | 알림 메일 1통 | 1 | 1 | 같음 | — | [비교] 6-3 |
| 7 API | 목록·타입 필터·상세 응답 전체 | 응답 35개 (목록 2 · 필터 3 · 상세 30), `total_count` 30 | 같음. 다른 응답 0개 | 같음 | — | [비교] 7-1, 7-1b |

- **검색 두 줄이 달라진 이유:** 원본은 번호가 같은 이미지("Rye Bread" 39, "Baking Soda" 42)를 빵 페이지(Bagel 39, Bammy 42)로 잘못 이었다. `notes/problems.md` 「P8」의 결정(A)은 이 차이를 고치지 않는 것이다. 이 결정을 받아들이시려면 `tests/golden/search.json`을 바꿀지를 정해 주셔야 한다.
- **keep.md 표기와 원본 기록이 다른 곳 (변화 아님):**
  - 7절 "전체 31개", "상세 31개": 원본 기록에서도 API 목록은 `total_count` 30, 상세는 30개다. 31은 DB의 페이지 수(루트 페이지 포함)다.
  - 6절 "폼 필드 5개": 원본 기록에는 머리글의 검색칸 `q`와 `csrfmiddlewaretoken`도 함께 있다. 지금도 같다.
- **☰ 메뉴 결과의 근거(⑦)에 대한 주의:**
  - ⑦은 이번 보고 직전에 다시 돌린 것이 아니다. 실제 DB를 올린 뒤 같은 세션에서 돌린 결과다(서버 `.venv312`, `127.0.0.1:8765`).
  - 그 뒤 앱 코드와 템플릿은 바뀌지 않았다. 바뀐 것은 `notes/problems.md`뿐이다.
  - 다시 보시려면: `.venv312/bin/python manage.py runserver 127.0.0.1:8765` → `uv run --with playwright python tests/browser_menu.py http://127.0.0.1:8765`

### 확인하지 못한 줄과 직접 볼 방법

| 줄 | 왜 못 봤나 | 직접 볼 방법 |
|---|---|---|
| 4 매장: 목요일도 "closed"로 나오는 버그 | 기준 시각 5개에 목요일이 없다(테스트와 기록 모두) | `.venv312`로 서버를 띄우고 컴퓨터 시각을 목요일 영업시간으로 맞춘 뒤 `/locations/reykjavik/`에서 "Sorry, this location is currently closed"가 나오는지 본다 |
| 1 메뉴: 화면별 로고 문구 "The Wagtail Bakery" | 테스트는 로고 링크가 `/`인지만 본다 | 브라우저로 홈과 빵 상세 한 곳을 열어 왼쪽 위 로고 글자를 본다 |
| keep.md 밖: 푸터 아이콘, 탭 제목, 히어로 사진, 블로그 발행일 표시 | 체크리스트에 없어 기록이 없다(gap R3 · R7 · R9) | 원본 화면과 나란히 보려면 레거시 환경이 필요하다. 레거시는 지금 코드와 DB로는 뜨지 않는다(⑥). `legacy-start` 체크아웃과 DB 백업을 쓴 별도 폴더가 있어야 한다 |

## 4. 데이터

| 항목 | 올리기 전 (`data/bakerydemodb.before-upgrade`) | 지금 (`bakerydemodb`) | 결과 | 유저 영향 | 근거 |
|---|---|---|---|---|---|
| 페이지 수 | 31 | 31 | 같음 | — | ⑨ |
| 이미지 수 | 37 | 37 | 같음 | — | ⑨ |
| 페이지 열 (id · 경로 · 제목 · slug · URL · 공개 · 타입 · 발행일) | 기록과 같음 | 같음 | 같음 | — | [비교] 8-2 |
| 이미지 열 (id · 제목 · 파일 · 크기 · 컬렉션), 파일이 디스크에 있음 | 기록과 같음 | 같음 | 같음 | — | [비교] 8-3, 데이터 테스트 ok(④) |
| 앱 테이블 20개 (StreamField 포함) | 기록과 같음 | 같음 | 같음 | — | [비교] 8-4 |
| 문의 제출 기록 | 1 | 1 | 같음 | — | ⑨ |
| 검색 기록 (검색어 / 날짜별 히트) | 3 / 3 | 3 / 3 (보고 뒤 정리함. 처음 확인 때는 9 / 10) | 같음 | — | ⑨, ⑩, ⑬ |
| DB 백업 해시 | `b0dd76d…` | 두 백업 모두 `b0dd76d…` | 그대로 | — | ⑤ |

- **검색 기록이 늘어난 이유 (제 실수):**
  - 원래 기록 3건과 3행은 id · 검색어 · 날짜 · 히트 수까지 그대로 남아 있다(⑩).
  - 늘어난 것은 2026-12-09 날짜의 검색어 6개(iceland · baguette · bread · soda · xyzzy · yeast)와 london 히트 1행이다.
  - 원인은 P8을 진단할 때 제가 실제 DB에 대고 검색 화면을 8번 불렀기 때문이다. 검색 화면은 부를 때마다 기록을 남긴다.
  - 기능 테스트는 복사본을 쓰므로 원인이 아니다.
  - 사람이 지우기로 정했다(2026-12-09). 날짜가 2026-12-09인 히트 7행을 지우고, 히트가 하나도 남지 않은 검색어 6개(id 4~9)를 지웠다.
  - 지운 뒤 id · 검색어 · 날짜 · 히트 수가 올리기 전 내보낸 기록(`data/search-queries.before-upgrade.json`)과 같다(⑬).

## 5. 커밋

| 항목 | 기대 | 지금 | 결과 | 근거 |
|---|---|---|---|---|
| 원본 태그 `legacy-start` | `e6ce35a` | `e6ce35a` | 그대로 | ⑪ `git rev-parse 'legacy-start^{commit}'` |
| 베이스라인 | 태그 `baseline-upgrade` | `ee9955d` (HEAD) | 있음 | ⑪, `git log --decorate --oneline` |
| 올린 결과 커밋 | 베이스라인 위에 한 개 | 없음. 바뀐 파일 22개와 새 파일 3묶음이 커밋되지 않은 채 남음 | **미충족** | ⑫ `git status --short` |

- 커밋되지 않은 것: 앱 코드 21개, `notes/problems.md`, 새 마이그레이션 2개, `bakerydemo/static/wagtailfontawesome/`. 여기에 이 보고 `notes/report.md`가 더해진다.

## 사람이 판단할 것
1. **검색(P8):** `bread`와 `soda`의 결과가 하나씩 줄어든 것을 받아들일지. 받아들이시면 `tests/golden/search.json`을 직접 바꾸셔야 테스트가 모두 통과한다.
2. **커밋:** 위를 정한 뒤 올린 결과를 커밋하실지.

다시 요청하실 때: "report.md를 ○○ 기준으로 다시 써 줘"

## 근거 명령 (모두 저장소 루트에서 실행)

| # | 명령 | 출력 요지 |
|---|---|---|
| ① | `.venv/bin/python -c "import sys, django, wagtail; print(...)"` · `.venv312/bin/python -c …` | `3.10.22 4.0.10 2.16.3` / `3.12.16 6.0.11 8.1.1` |
| ② | `.venv312/bin/python manage.py check` · `showmigrations \| grep -c "\[ \]"` · `makemigrations --check --dry-run` | W003만 · `0` · `No changes detected` |
| ③ | `.venv312/bin/python -W ignore manage.py shell -c "exec(open('<scratchpad>/perline.py').read())"`. 실제 DB의 복사본에서 기능 테스트를 판정 없이 돌려 값을 뽑고 `tests/golden/*.json`과 줄마다 견준다. 이 실행의 `Ran 8 tests OK`는 판정을 뺀 실행이라 테스트 결과가 아니다 | 줄마다 「같음」, 「다름」은 5-1 `'bread'`, `'soda'` 둘뿐 |
| ④ | `.venv312/bin/python -W ignore manage.py test tests --testrunner=tests.runner.CopyDBRunner -v 2` · `git show baseline-upgrade:tests/test_features.py \| grep -c …` · `git diff --stat baseline-upgrade -- tests/` · `git status --short tests/` | `Found 8 test(s).` · `Ran 8 tests in 1.784s` · `FAILED (failures=1)` · `8`/`8` · 출력 없음 |
| ⑤ | `shasum data/bakerydemodb.wagtail-2.16 data/bakerydemodb.before-upgrade` · `python3 ../setup/kituv.py pip freeze -p .venv` → `diff data/freeze-2.16.txt` | 둘 다 `b0dd76db525dbfb787e111b4787ec5de64830a28` · `37` · `freeze-same` |
| ⑥ | `.venv/bin/python manage.py check` | `ModuleNotFoundError: No module named 'wagtail.admin.panels'` |
| ⑦ | `uv run --with playwright python tests/browser_menu.py http://127.0.0.1:8765` (서버 `.venv312`, 실제 DB를 올린 뒤) | `ok` 20줄, `exit=0` |
| ⑧ | `.venv312`에서 `/contact-us/`의 `purpose` 드롭다운 항목 추출 · `tests/golden/data.json`의 `base_formfield` Purpose `choices` | `['Comment', 'Question', 'Feedback']` · `'Comment, Question, Feedback'` |
| ⑨ | 두 DB 파일을 sqlite 읽기 전용으로 열어 셈 | 전: pages 31, images 37, query 3, hits 3, formsubmission 1 / 지금: 31, 37, 9, 10, 1 |
| ⑩ | 지금 DB의 `wagtailsearchpromotions_query`와 `…querydailyhits`를 읽기 전용으로 조회 | 원래 3건 그대로, 2026-12-09 날짜 행이 7개 더 있음 |
| ⑪ | `git rev-parse 'legacy-start^{commit}' 'baseline-upgrade^{commit}'` | `e6ce35a…` · `ee9955d…` |
| ⑫ | `git status --short` | ` M` 22줄, `??` 3줄 |
| ⑬ | (정리) `.venv312`의 `manage.py shell`에서 `QueryDailyHits.objects.filter(date=2026-12-09).delete()` → `Query.objects.filter(daily_hits__isnull=True).delete()`, 이어서 지금 DB를 읽기 전용으로 열어 내보낸 기록과 견줌 | `(7, {'…QueryDailyHits': 7})` · `(6, {'…Query': 6})` · `3 3 same: True` |
