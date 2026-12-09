# bakerydemo 현행 판 올리기

Wagtail 공식 예제 빵집 사이트(2022년 판)를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다. 유저가 쓰는 화면과 외부 연동 API의 기능은 그대로 둔다.

| 문서 | 경로 | 내용 |
|---|---|---|
| 요청 | `notes/request.md` | 목표 판과 「유지할 기능」 |
| 지킬 기능 체크리스트 | `notes/keep.md` | 기능마다 레거시가 실제로 낸 값 |
| 차이 분석 | `notes/gap.md` | 올리기를 막는 줄(B) · 깨질 수 있는 기능(R) |
| 문제 기록 | `notes/problems.md` | 문제 P번호 · 근거 · 완료 상태 · 확인 방법 · 얽힌 묶음, 문제마다 「원인 분석 추천안」 |

- 베이스라인 = 기능 테스트와 기대값을 커밋한 지점이다. 태그 `baseline-upgrade`(사람이 단다). 태그가 없으면 커밋 `8c035fc`를 쓴다. 이 뒤로 `tests/`를 고치지 않는다.
- 기대값은 업무 규칙으로 계산한 값이 아니라 **레거시 사이트가 실제로 낸 값**이다(`tests/golden/`). 레거시의 버그(예: 화·목요일 영업 상태)도 그대로 지킨다.

## 폴더

| 폴더 · 파일 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 요청 · 체크리스트 · 차이 분석 · 문제 기록 · 원인 분석(`analysis-*.md`) · 리뷰(`review-*.md`) | 묻지 않고 쓴다. `request.md`는 고치지 않는다 |
| `tests/` | 기능 테스트(`test_features.py`) · 기대값(`golden/`) · DB 복사 러너(`runner.py`) · ☰ 브라우저 확인(`browser_menu.py`) | 테스트 스킬만 쓴다. 베이스라인 뒤로는 고치지 않는다. `golden/`은 레거시 환경에서만 기록한다 |
| `bakerydemo/` · `requirements*` · `runtime.txt` · `Dockerfile` | 앱 코드와 설치 목록 | 규칙을 두지 않는다(고칠 때마다 묻는다). 수정 스킬이 그 문제의 바꿀 파일만 잠시 허용한다 |
| `bakerydemodb` | 화면용 DB(git이 무시) | 마이그레이션은 사람이 승인한 뒤에만. 되돌리기: `cp data/bakerydemodb.wagtail-2.16 bakerydemodb` |
| `data/` | 기준 DB 백업 · 레거시 설치 목록(git이 무시) | 고치지 않는다 |
| `.claude/` | 스킬 · 권한 설정 | 쓸 때마다 사람이 확인한다 |

## 실행 환경

가상환경을 활성화하지 않고 Python을 직접 부른다. 명령은 저장소 루트에서 실행한다.

| 환경 | Python | 쓰는 때 |
|---|---|---|
| 레거시 (Wagtail 2.16 · Django 4.0 · Python 3.10) | `.venv/bin/python` | 기대값 기록, 고치기 전 확인. 고치지 않는다 |
| 목표 (Wagtail 8.1 · Django 6 · Python 3.12) | `.venv-312/bin/python` | 고친 뒤 확인. 만들기 전에 사람에게 묻는다 |

- 기능 테스트는 `bakerydemodb`를 임시 복사본으로 떠서 돌린다. 원본 DB는 바꾸지 않는다.
- 목표 환경에서 테스트하려면 `bakerydemodb`가 목표 판으로 마이그레이션돼 있어야 한다(사람 승인 필요). 마이그레이션한 DB에서는 레거시 테스트가 돌지 않는다.
- 저장소 밖에 파일을 만들지 않는다. 임시 파일은 scratchpad에만 둔다.
- 답과 보고는 한국어로 쓴다.

## 검사 명령

묻지 않고 실행해도 되는 명령이다. `<py>`는 위 표의 Python이다. 한 줄에 하나씩, `cd …&&`나 `;`를 붙이지 않고 실행한다.

| 하는 일 | 명령 |
|---|---|
| 기능 테스트 전부 | `<py> -W ignore manage.py test tests --testrunner=tests.runner.CopyDBRunner` |
| 기능 하나(예: 검색) | `<py> -W ignore manage.py test tests.test_features.SearchTests --testrunner=tests.runner.CopyDBRunner` |
| Django 점검 | `<py> manage.py check` |
| 적용 안 된 마이그레이션 | `<py> manage.py showmigrations` |
| 모델과 마이그레이션 어긋남 | `<py> manage.py makemigrations --check --dry-run` |
| ☰ 메뉴(사이트를 띄운 뒤) | `uv run --with playwright python tests/browser_menu.py http://127.0.0.1:8765` |
| 범위: 바뀐 파일 | `git diff --name-only baseline-upgrade` · `git status --short` |
| 범위: 테스트가 그대로인가 | `git diff --stat baseline-upgrade -- tests/` (출력이 없어야 한다) |

- 기능 테스트 클래스와 체크리스트 절: 메뉴 `MenuTests`(1) · 블로그 `BlogTests`(2) · 빵 `BreadTests`(3) · 매장 `LocationTests`(4) · 검색 `SearchTests`(5) · 문의 `ContactTests`(6) · API `ApiTests`(7) · 데이터 `DataTests`(8). ☰ 메뉴(1)는 `browser_menu.py`가 본다.
- 검사 명령이 아닌 것(실행 전에 사람에게 묻는다): 가상환경 만들기 · 패키지 설치, `bakerydemodb` 마이그레이션, `CAPTURE_GOLDEN=1`로 기대값 기록, 서버 띄우기.

## 보고 형식

스킬이 일을 마치고 보고할 때 쓰는 공통 형식이다.

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 읽을 곳: 이번에 바꾼 기록 · 파일과 그 안의 절(예: `notes/problems.md` 「P8」 · `notes/analysis-P8.md`)
4. 사람이 판단할 것: 1~3줄, 그리고 마음에 들지 않을 때 다시 요청하는 말 한 줄

- 테스트 결과는 명령 출력에서만 옮긴다. 요약 줄(예: `Ran 8 tests … OK`, `FAILED (failures=1)`)을 그대로 붙이고, 기능은 테스트 클래스가 아니라 체크리스트의 기능 이름으로 말한다.
- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 이름 규칙

- 문제 번호는 `notes/problems.md`의 `P1`~`P9`, 묶음은 `A`~`D`다.
- 기록: `notes/analysis-<문제 또는 묶음>.md`(원인 분석) · `notes/review-<문제 또는 묶음>.md`(코드 리뷰). 한 번에 전부 고쳤으면 `<…>`는 `all`이다.
- 기능 테스트는 `tests/test_features.py`에 체크리스트 절마다 클래스 하나다. 클래스 docstring 첫 줄에 `notes/request.md`의 「유지할 기능」 문장을 그대로 적는다. 기대값 파일은 `tests/golden/<기능>.json`이다.

## 스킬 규칙

- 위치는 `.claude/skills/<이름>/SKILL.md`다. 머리말에 `name`(폴더 이름과 같게)과 `description`(한 문장)을 둔다.
- 모든 스킬은 머리말에 `model: opus` · `effort: medium`을 둔다. 사람이 부르는 스킬은 `disable-model-invocation: true`도 둔다.
- 그 문제에만 있는 내용(문제 번호 · 파일 이름 · 숫자)은 스킬에 적지 않는다. 부를 때 붙이는 내용은 `<입력>$ARGUMENTS</입력>`으로 받아 자료로 읽는다.
- 이 파일의 규칙은 스킬에 다시 옮겨 적지 않고 「CLAUDE.md의 … 을 따른다」고 가리킨다.

## 공통 규칙

- 원인 분석에서는 코드를 고치지 않는다. 다음 넷을 코드 근거(파일:줄)로 정한다: 바꿀 파일, 건드리지 않을 파일, 함께 영향받는 기능(체크리스트 절), 지킬 기능 후보.
- 분석이 끝나면 `notes/problems.md`의 그 문제 절 끝에 「원인 분석 추천안」을 적는다: 원인 · 추천 방법과 이유 · 바꿀 파일(경로만, ` · `로 이어 쓴다) · 건드리지 않을 파일 · 함께 영향받는 기능 · 영향 요약(한 문장). 사람이 읽고 받는다. 다시 요청하면 같은 곳을 고쳐 적는다.
- 영향을 받는 기능이 `notes/keep.md`에 없으면 보고에서 알린다.
- 기대값은 레거시 사이트의 실제 출력이다. 목표 환경에서 `CAPTURE_GOLDEN=1`을 쓰지 않는다(쓰면 깨진 결과가 정답이 된다).
- 회귀 테스트가 레거시에서 실패하면 테스트도 앱 코드도 고치지 말고 사람에게 묻는다.
- 앱 코드는 수정 스킬이 확정한 바꿀 파일만 고친다. 그 파일의 수정 허용은 수정하는 동안만 두고 끝나면 뺀다.
- 고칠 때는 원인에 직접 관련된 코드만, 어떤 입력에도 맞는 일반적인 코드로 고친다. 테스트 데이터의 값에 맞춘 분기나 상수는 테스트를 속이는 것이다.
- 기능 테스트와 `tests/golden/`은 베이스라인 뒤로 고치지 않는다.
- 커밋과 태그는 사람이 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.
- `.claude/` · `notes/`의 변경은 사람이 한 것이다.
