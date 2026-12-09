# bakerydemo 현행 판 올리기 — 검증 기준

- 검증 기준 = 판을 올리기 전후에 바뀌면 안 되는 기능(회귀 테스트)과, 「올리기가 끝났다」고 볼 조건, 고쳐도 되는 파일의 목록이다.
- 요청: `notes/request.md` · 지킬 기능 체크리스트: `notes/keep.md` · 문제 기록: `notes/problems.md` · 규칙과 명령: `CLAUDE.md`
- 테스트가 「맞다」고 볼 값은 **레거시 사이트(Wagtail 2.16)가 실제로 낸 값**이다(`tests/golden/`, 베이스라인 커밋에 들어 있다). 목표 판에서 다시 기록하지 않는다(다시 기록하면 깨진 결과까지 정답이 된다).
- 베이스라인: 태그 `baseline-upgrade`(사람이 단다). 태그가 없으면 커밋 `8c035fc`를 쓴다.
- 표의 번호(K1 …, D1 …)는 「기능 한 줄 → 테스트 → 검사 출력」을 잇는 고리다. 사람은 기능 이름으로 읽는다.

## 목표

| 구성 | 지금(레거시) | 목표 |
|---|---|---|
| Python | 3.10.22 (`.venv`) | 3.12.x (`.venv-312`) |
| Django | 4.0.10 | 6.0.x |
| Wagtail | 2.16.3 | 8.1.x |

- 범위는 유저가 쓰는 화면과 외부 연동 API다. 관리 화면(`/admin/`)과 운영 배포 설정(`settings/production.py`, `requirements/production.txt`, `runtime.txt`, `Dockerfile`)은 범위 밖이다(`notes/problems.md` 「올리지 않은 줄」).
- 원본 가상환경 `.venv`는 레거시 확인용으로 그대로 남긴다.

## 유지할 기능 (회귀 테스트: 올리기 전후 모두 통과)

| 번호 | 유지할 기능 (`notes/request.md` 그대로) | 확인하는 것 (`notes/keep.md`) | 테스트 | 기대값 |
|---|---|---|---|---|
| K1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다 | 위 메뉴 6개와 순서, 로고 → `/`, 홈에서 닿는 화면 38곳의 응답 코드(태그 링크 8개는 301) | `MenuTests` | `tests/golden/menu_screens.json` |
| K1-m | 메뉴: 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | 너비 375px에서 처음에 닫혀 있음, ☰를 누르면 6개 항목이 보임, 항목을 누르면 이동함(5개 화면) | `tests/browser_menu.py` | 스크립트 안의 항목 목록 |
| K2 | 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | 글 6개의 순서, 태그마다 남는 글과 리다이렉트 | `BlogTests` | `tests/golden/blog.json` |
| K3 | 빵: 빵마다 원산지와 종류가 보인다 | 목록 11개의 제목·Origin·Type, `?page=2`와 `?page=x`, 상세 11곳 | `BreadTests` | `tests/golden/breads.json` |
| K4 | 매장: 영업시간과 영업 상태 문구가 보인다 | 매장 6곳의 순서, 요일별 영업시간, 기준 시각 5개의 상태 문구(화·목요일 버그 포함) | `LocationTests` | `tests/golden/locations.json` |
| K5 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | 검색어 8개의 결과 건수·순서·구분, 결과가 없을 때와 빈 검색어의 문구 | `SearchTests` | `tests/golden/search.json` |
| K6 | 문의: 문의를 보내면 감사 화면이 뜬다 | 폼 필드 5개, 감사 문구, 알림 메일 1통 | `ContactTests` | `tests/golden/contact.json` |
| K7 | 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다 | 목록 2쪽, 타입 필터 3개, 상세 31개의 JSON 전체 | `ApiTests` | `tests/golden/api_pages.json` |
| K8 | 데이터: DB의 페이지와 이미지가 그대로다 | 페이지 31개·이미지 37개, 페이지·이미지 열, 이미지 파일이 디스크에 있음, 앱 테이블(StreamField 포함) | `DataTests` | `tests/golden/data.json` |

## 완료 기준 (아래가 모두 참이면 끝)

명령은 저장소 루트에서 실행한다. `<base>` = 베이스라인.

| 번호 | 완료 기준 | 확인 명령 | 됐다고 보는 출력 |
|---|---|---|---|
| D1 | 목표 판으로 돈다 | `.venv-312/bin/python -c "import sys, django, wagtail; print(sys.version.split()[0], django.__version__, wagtail.__version__)"` | `3.12.` · `6.0.` · `8.1.`로 시작하는 세 값 |
| D2 | 앱이 오류 없이 뜬다 | `.venv-312/bin/python manage.py check` | `ERRORS:` 줄이 없다 |
| D3 | DB가 목표 판 구조다 | `.venv-312/bin/python manage.py showmigrations` | `[ ]` 줄이 없다 |
| D4 | 모델과 마이그레이션이 맞는다 | `.venv-312/bin/python manage.py makemigrations --check --dry-run` | `No changes detected` |
| D5 | 유지할 기능 K1~K8이 그대로다 | `.venv-312/bin/python -W ignore manage.py test tests --testrunner=tests.runner.CopyDBRunner` | `Ran 8 tests`와 `OK` (8보다 적으면 미완료) |
| D6 | ☰ 메뉴(K1-m)가 그대로다 | 목표 판으로 서버를 띄운 뒤 `uv run --with playwright python tests/browser_menu.py http://127.0.0.1:8765` | `ok` 20줄, `FAIL` 없음, 종료 코드 0 |
| D7 | 기대값과 테스트가 그대로다 | `git diff --stat <base> -- tests/` · `git status --short tests/` | 두 명령 모두 출력 없음 |
| D8 | 바꾼 파일이 변경 범위 안에만 있다 | `git diff --name-only <base>` · `git status --short` | 아래 「고칠 파일」, `notes/`, `harness/CONTRACT.md`, `CLAUDE.md`, `.claude/settings.json`, `.claude/skills/`만 나온다 |
| D9 | 원본 가상환경이 그대로다 | `python3 ../setup/kituv.py pip freeze -p .venv` 출력을 `data/freeze-2.16.txt`와 비교 | 37줄 모두 같다 |
| D10 | 원본 DB 백업이 그대로다 | `shasum data/bakerydemodb.wagtail-2.16` | `b0dd76db525dbfb787e111b4787ec5de64830a28` |
| D11 | 리뷰에서 필수 수정이 없다 | `review-diff` 결과(`notes/review-*.md`) | 「필수 수정」이 「없음」 |
| D12 | 기준점과 올린 결과가 커밋되어 있다 (사람이 한다) | `git log --decorate --oneline` · `git status --short` | 베이스라인 위에 올린 결과 커밋이 있고, 커밋할 변경이 남지 않았다 |

- D5는 `bakerydemodb`를 복사해 쓰므로 D3(실제 DB 마이그레이션, 사람 승인)이 먼저다.
- D5의 `OK`가 레거시 환경(`.venv`)에서 나온 것이면 완료로 보지 않는다. 명령의 Python이 `.venv-312`인지 본다.

## 변경 범위

### 고칠 파일 (후보)

`notes/problems.md`의 문제 P1~P9 근거에서 모았다. 문제마다 「원인 분석 추천안」이 바꿀 파일을 확정하면 그 목록으로 줄인다. 이 목록 밖을 고쳐야 하면 사람에게 먼저 묻는다.

| 파일 | 문제 | 무엇 때문에 |
|---|---|---|
| `requirements/base.txt` | P1 · P6 | 판 고정, `wagtailfontawesome` |
| `bakerydemo/settings/base.py` | P2 · P5 · P6 | `wagtail.core` 앱, `modeladmin` 앱, `wagtailfontawesome` 앱 |
| `bakerydemo/urls.py` | P2 | `wagtail.core` 경로 |
| `bakerydemo/base/models.py` | P2 · P4 · P5 | 옛 경로, 편집 패널, 중복 snippet 등록 |
| `bakerydemo/blog/models.py` | P2 · P4 | 옛 경로, 편집 패널 |
| `bakerydemo/breads/models.py` | P2 · P4 · P5 | 옛 경로, 편집 패널, 중복 snippet 등록 |
| `bakerydemo/locations/models.py` | P2 · P4 | 옛 경로, 편집 패널 |
| `bakerydemo/base/blocks.py` | P2 | 옛 경로 |
| `bakerydemo/base/templatetags/navigation_tags.py` | P2 | 옛 경로 |
| `bakerydemo/base/management/commands/load_initial_data.py` | P2 | 옛 경로 |
| `bakerydemo/base/wagtail_hooks.py` | P5 | `modeladmin` |
| `bakerydemo/search/views.py` | P2 · P7 · P8 | 옛 경로, `Query` 경로, 검색 결과 누락 |
| `bakerydemo/templates/includes/head.html` | P6 | `{% fontawesome_css %}` |
| `bakerydemo/{base,blog,breads,locations}/migrations/` 기존 파일 8개 | P3 | 옛 경로 |
| `bakerydemo/{base,blog}/migrations/` 새 파일 | P9 | 라이브러리 기본값이 바뀐 몫의 새 마이그레이션 |
| `bakerydemo/static/wagtailfontawesome/` 새 파일 | P6 | P6의 추천안이 「같은 경로로 옮겨 두기」일 때만 |
| `bakerydemodb` (git 밖) | P9 | 목표 판 마이그레이션. 사람이 승인한 뒤에만 |

### 고치지 않을 파일

| 파일 · 폴더 | 이유 |
|---|---|
| `tests/` 전부(기대값 `tests/golden/` 포함) | 베이스라인 뒤로 고치지 않는다(완료 기준 D7) |
| `notes/request.md` | 요청 원문 |
| `.venv/` | 레거시 확인용 원본 가상환경(완료 기준 D9) |
| `data/` | 기준 DB 백업과 레거시 설치 목록(완료 기준 D9 · D10) |
| `bakerydemo/settings/production.py` · `requirements/production.txt` · `requirements.txt` · `runtime.txt` · `Dockerfile` · `docker-compose.yml` | 운영 배포 설정, 범위 밖(gap B2 · B9 · B10) |
| `bakerydemo/settings/dev.py` | `BASE_URL` 이름 바뀜은 경고만 나고 체크리스트 밖(gap R8) |
| `bakerydemo/templates/` 중 `includes/head.html` 밖의 전부 | 화면 HTML이 기대값과 같아야 한다 |
| `bakerydemo/static/` 중 새 `wagtailfontawesome/` 밖의 전부(jQuery · bootstrap.js · CSS) | 판 올리기와 무관한 정적 파일(gap R10) |
| `bakerydemo/media/` | 이미지 원본(완료 기준 K8) |
| `../setup/` | 셋업 키트, 저장소 밖 |
