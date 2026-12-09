# 문제 기록 (초안)

`notes/gap.md`의 차이 분석을 문제 단위로 묶었다. 어느 문제를 올릴지는 담당자가 고른다.

- 목표: Wagtail 8.1 · Django 6 · Python 3.12 (`notes/request.md`)
- 올린 기준: (1) 올리기(설치·실행)를 막는 줄, (2) `notes/keep.md` 체크리스트의 기능을 깨뜨릴 수 있는 줄
- 공통 확인 명령
  - 기능 테스트: `python manage.py test tests --testrunner=tests.runner.CopyDBRunner`
  - ☰ 메뉴: 사이트를 띄운 뒤 `uv run --with playwright python tests/browser_menu.py <url>`
- "gap"은 `notes/gap.md`의 행 번호다

## 얽힌 문제 묶음

| 묶음 | 문제 | 왜 함께 풀어야 하나 |
|---|---|---|
| A | P1 · P2 · P3 · P4 · P5 | 하나라도 남으면 새 판에서 앱을 불러오는 단계(`manage.py check`)부터 실패한다. 그러면 나머지가 풀렸는지 확인할 수 없다 |
| B | P1 · P6 | `wagtailfontawesome`을 의존성에서 빼는 일(P1)과 화면 템플릿에서 태그를 걷어 내는 일(P6)은 같은 변경이다 |
| C | P7 · P8 | 둘 다 검색 화면(`bakerydemo/search/views.py`)을 고친다. P7을 풀어야 P8의 결과를 확인할 수 있다 |
| D | P9 → A 전부 | 실제 DB 마이그레이션은 묶음 A가 끝나야 돌릴 수 있다 |

## 문제

### P1. 판 고정 때문에 목표 판을 설치할 수 없다
- 근거 (gap B1, R12)
  - `requirements/base.txt:1` `Django>=4.0,<4.1`
  - `requirements/base.txt:3` `wagtail>=2.16,<2.17`
  - `requirements/base.txt:4` `wagtailfontawesome>=1.1.3,<1.2`
  - `requirements/base.txt:5` `django-debug-toolbar>=3.2,<4`
  - 디버그 툴바는 `bakerydemo/urls.py:5,24`, `bakerydemo/settings/base.py:66,78`에서 쓴다
- 깨는 것: 설치 단계 (올리기를 막음)
- 얽힘: 묶음 A, 묶음 B
- 완료 상태: Python 3.12 새 가상환경에 `requirements/base.txt`를 설치하면 충돌 없이 Wagtail 8.1.x, Django 6.0.x가 깔린다
- 확인 방법
  1. `uv venv --python 3.12 .venv-312`
  2. `uv pip install --python .venv-312/bin/python -r requirements/base.txt`가 오류 없이 끝난다
  3. `uv pip list --python .venv-312/bin/python | grep -iE "wagtail|django"`에서 wagtail 8.1.x, django 6.0.x가 보인다

### P2. `wagtail.core` 경로를 불러오지 못한다
- 근거 (gap B4)
  - `bakerydemo/settings/base.py:60`
  - `bakerydemo/urls.py:9`
  - `bakerydemo/base/models.py:16-17`
  - `bakerydemo/blog/models.py:14-15`
  - `bakerydemo/breads/models.py:10-11`
  - `bakerydemo/locations/models.py:9,11`
  - `bakerydemo/search/views.py:5`
  - `bakerydemo/base/blocks.py:3`
  - `bakerydemo/base/templatetags/navigation_tags.py:3`
  - `bakerydemo/base/management/commands/load_initial_data.py:8`
- 깨는 것: 앱 시작 (올리기를 막음). 결과적으로 체크리스트 1~8 전부가 깨진다
- 얽힘: 묶음 A
- 완료 상태: 마이그레이션을 뺀 코드에 `wagtail.core`가 남아 있지 않고, 새 판에서 `manage.py check`가 오류 없이 끝난다
- 확인 방법
  - `grep -rn "wagtail\.core" bakerydemo --include='*.py' | grep -v /migrations/`의 결과가 없다
  - `.venv-312/bin/python manage.py check`가 "System check identified no issues"로 끝난다

### P3. 옛 마이그레이션 파일이 `wagtail.core`를 불러온다
- 근거 (gap B5)
  - `bakerydemo/base/migrations/0001_initial.py`, `0002_auto_20170329_0055.py`
  - `bakerydemo/blog/migrations/0001_initial.py`, `0003_auto_20170329_0055.py`
  - `bakerydemo/breads/migrations/0001_initial.py`, `0003_auto_20170329_0055.py`
  - `bakerydemo/locations/migrations/0001_initial.py`, `0003_auto_20170329_0055.py`
- 깨는 것: `migrate` (올리기를 막음). 체크리스트 8(데이터)
- 얽힘: 묶음 A, 묶음 D
- 완료 상태: 마이그레이션 파일에 `wagtail.core`가 없고, 마이그레이션 목록을 오류 없이 읽는다
- 확인 방법
  - `grep -rln "wagtail\.core" bakerydemo/*/migrations`의 결과가 없다
  - `.venv-312/bin/python manage.py showmigrations`가 오류 없이 목록을 낸다

### P4. 편집 패널 API가 없어졌다
- 근거 (gap B6)
  - `bakerydemo/blog/models.py:13,16,18`
  - `bakerydemo/breads/models.py:7,14`
  - `bakerydemo/locations/models.py:10,13`
  - `bakerydemo/base/models.py:8,19`
  - 쓰는 클래스: `edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`
- 깨는 것: 모델 불러오기 (올리기를 막음). 결과적으로 체크리스트 1~8 전부가 깨진다
- 얽힘: 묶음 A
- 완료 상태: 위 이름이 코드에 없고, `manage.py check`가 통과한다
- 확인 방법
  - `grep -rnE "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" bakerydemo --include='*.py' | grep -v /migrations/`의 결과가 없다
  - `.venv-312/bin/python manage.py check`가 통과한다

### P5. `modeladmin`이 Wagtail 본체에서 빠졌다
- 근거 (gap B7)
  - `bakerydemo/settings/base.py:57`
  - `bakerydemo/base/wagtail_hooks.py:1-2,71-72`
  - 같은 모델의 중복 등록: `bakerydemo/base/models.py:26,85`, `bakerydemo/breads/models.py:19,40,62` (`@register_snippet`)
- 깨는 것: 앱 시작 (올리기를 막음). `wagtail_hooks`는 시작할 때 불러온다
- 얽힘: 묶음 A
- 완료 상태: `wagtail.contrib.modeladmin`을 쓰지 않고, 같은 모델을 두 번 등록하지 않으며, `manage.py check`가 통과한다
- 확인 방법
  - `grep -rn modeladmin bakerydemo --include='*.py'`의 결과가 없다
  - `manage.py check`가 통과한다
  - (범위 밖이지만 보고 싶다면) `/admin/`에 "Bread Categories", "Bakery Misc" 메뉴가 남아 있다

### P6. `wagtailfontawesome` 패키지를 새 판에서 쓸 수 없다
- 근거 (gap B3, R3)
  - `requirements/base.txt:4`
  - `bakerydemo/settings/base.py:65`
  - `bakerydemo/templates/includes/head.html:30-31` (`{% load wagtailfontawesome %}`, `{% fontawesome_css %}`)
  - 설치된 1.1.4는 `wagtail.core`와 `pkg_resources`를 import한다. 최신 1.2.1도 같은지는 확인하지 않았다
- 깨는 것: 모든 유저 화면이 `head.html`을 쓰므로, 태그가 깨지면 체크리스트 1~6 화면 전부가 오류를 낸다
- 얽힘: 묶음 B
- 완료 상태
  - 모든 화면이 200으로 응답한다
  - `<head>`에 원본과 같은 `<link rel="stylesheet" href="/static/wagtailfontawesome/css/fontawesome.css">`가 있고, 그 주소가 200을 낸다
- 확인 방법
  - 기능 테스트 중 `MenuTests`가 통과한다
  - 브라우저에서 아무 화면이나 열어 소스 보기로 위 `<link>`를 찾고, 그 CSS 주소를 직접 열어 본다

### P7. 검색 기록 모델 `Query`의 경로가 바뀌었다
- 근거 (gap B8)
  - `bakerydemo/search/views.py:6` `from wagtail.search.models import Query`
  - 쓰는 곳: `bakerydemo/search/views.py:38-41`
- 깨는 것: 검색 화면 (체크리스트 5). import가 실패하면 URL 설정을 불러오는 단계에서 사이트 전체가 멈춘다
- 얽힘: 묶음 C
- 완료 상태: `/search/?q=bread`가 200으로 결과를 내고, 검색할 때 오류가 나지 않는다
- 확인 방법
  - 브라우저에서 위 메뉴 검색창에 `bread`를 넣는다
  - 기능 테스트 중 `SearchTests`가 오류(ERROR) 없이 실행된다. 통과 여부는 P8이 정한다

### P8. 업그레이드 뒤 검색 결과에서 빵이 빠진다
- 근거 (gap R1)
  - `bakerydemo/search/views.py:23-35` (DB 검색일 때 글·빵·매장을 따로 검색해 합친다)
  - `bakerydemo/breads/models.py:143-144` (빵의 검색 필드)
  - 시험 업그레이드에서 `bread`는 Bagel이, `soda`는 Bammy가 빠졌다. 원인은 아직 모른다(색인 재생성 문제로 의심하지만 가설)
- 깨는 것: 체크리스트 5(검색)
- 얽힘: 묶음 C. 묶음 A가 끝나야 재현할 수 있다
- 완료 상태: `notes/keep.md` 5절의 표와 같다
  - `bread` 6건(Bagel 포함), `soda` 4건(Bammy 포함), `Iceland` 7건, `yeast` 1건, `baguette` 1건
  - `London`, `xyzzy`는 0건
  - 빈 검색어는 "You didn't search for anything!"
- 확인 방법
  - 기능 테스트 중 `SearchTests`가 통과한다
  - 브라우저에서 `bread`와 `soda`를 검색해 Bagel과 Bammy가 보이는지 본다

#### 원인 분석 추천안
- 원인: 레거시(Wagtail 2.16) 검색의 버그다. 이미지와 페이지를 구분하지 않고 번호만으로 결과를 이었다
  - 이미지 "Rye Bread"(id 39)가 `bread`에 맞자 같은 번호의 빵 페이지 Bagel(id 39)이 결과에 들어갔다
  - 이미지 "Baking Soda"(id 42)가 `soda`에 맞자 같은 번호의 빵 페이지 Bammy(id 42)가 결과에 들어갔다
  - 근거: `data/bakerydemodb.before-upgrade`의 `wagtailsearch_indexentry_fts`를 읽기 전용으로 조회. `bread`에 맞는 항목은 이미지 39, `soda`는 이미지 42였다. Bagel과 Bammy의 색인 항목(제목만 있고 본문은 빈 값)에는 그 단어가 없다
  - 2.16의 어느 코드가 번호만으로 이었는지는 열어 보지 않았다(추측)
  - Wagtail 8.1에서 `update_index`로 색인을 다시 만든 뒤에도 Bagel과 Bammy는 나오지 않는다. 이것이 올바른 결과다
- 추천 방법과 이유: **A. 고치지 않는다**(사람이 2026-12-09에 정함). 버그를 흉내 내는 코드(B)는 번호가 우연히 겹쳐 생긴 틀린 결과를 굳힌다
- 바꿀 파일: 없음(앱 코드)
- 건드리지 않을 파일: `bakerydemo/search/views.py` · `bakerydemo/breads/models.py` · `tests/` 전부(기대값을 바꿀지는 사람이 정한다)
- 함께 영향받는 기능: 5(검색)만. 다른 검색어 6개(`Iceland` · `yeast` · `baguette` · `London` · `xyzzy` · 빈 검색어)는 레거시와 같다
- 영향 요약: 새 판에서 `bread`는 5건, `soda`는 3건이 되며, 기대값을 바꾸기 전까지 기능 테스트 중 검색 하나가 실패한다

### P9. 실제 DB를 새 판으로 마이그레이션해야 한다
- 근거 (gap R4)
  - StreamField: `bakerydemo/base/models.py:124,174,306,350`, `bakerydemo/blog/models.py:70`, `bakerydemo/breads/models.py:101`, `bakerydemo/locations/models.py:142`
  - Wagtail 5.0부터 StreamField가 JSON 저장 방식으로 바뀌었다
  - 시험 업그레이드에서는 DB 복사본으로 2.16에서 8.1까지 한 번에 마이그레이션했고, 데이터 테스트가 통과했다. 실제 `bakerydemodb`에는 아직 돌리지 않았다
- 깨는 것: 체크리스트 8(데이터). 체크리스트 7(API)도 같은 데이터를 읽는다
- 얽힘: 묶음 D (P1~P5가 먼저)
- 완료 상태
  - `bakerydemodb`에 적용하지 않은 마이그레이션이 없다
  - 페이지 31개, 이미지 37개다
  - 데이터 테스트와 API 테스트가 통과한다
  - 마이그레이션 전 백업 `data/bakerydemodb.wagtail-2.16`이 그대로 있다
- 확인 방법
  - `.venv-312/bin/python manage.py showmigrations | grep "\[ \]"`의 결과가 없다
  - 기능 테스트 중 `DataTests`와 `ApiTests`가 통과한다
  - `shasum data/bakerydemodb.wagtail-2.16`이 `b0dd76db525dbfb787e111b4787ec5de64830a28`이다

## 올리지 않은 줄

| gap | 줄 | 이유 |
|---|---|---|
| B2 | `runtime.txt:1`, `Dockerfile:1,33` | 로컬 가상환경의 설치·실행은 막지 않는다. 배포 설정은 요청 범위 밖이다 |
| B9 | `requirements/production.txt:2,4-15` | 개발 설정(`settings.dev`)과 `requirements/base.txt`로는 막히지 않는다. 단, `requirements.txt:1`이 이 파일을 포함하므로 `requirements.txt`로 설치하는 방식이라면 막을 수 있어 따로 판단이 필요하다 |
| B10 | `bakerydemo/settings/production.py:51,54` | 운영 설정에서만 불러오는 코드다. 개발 실행과 체크리스트 확인에는 쓰이지 않는다 |
| R2 | `bakerydemo/search/views.py:38-41` (검색 기록 건수) | 체크리스트에 없는 결과다(keep.md 8절은 페이지와 이미지만 다룬다). import 오류 자체는 P7에 넣었다 |
| R5 | `bakerydemo/base/models.py:342-365`, `bakerydemo/blog/models.py:42-48,74` (새 마이그레이션 2개) | 기능은 깨지지 않는다. 막히는 것은 CI의 `makemigrations --check`(`.travis.yml:24`)뿐이다 |
| R6 | `bakerydemo/locations/models.py:185-197` | 시험 업그레이드에서 영업 상태 결과가 원본과 같았다(테스트 통과). 깨지지 않는다 |
| R7 | `bakerydemo/templates/base.html:7`, `bakerydemo/templates/includes/head.html:16-23` 등 (`self`) | 체크리스트 1의 메뉴 테스트는 통과했다. 탭 제목, 히어로 사진, 브레드크럼은 체크리스트에 없다 |
| R8 | `bakerydemo/settings/dev.py:8`, `bakerydemo/settings/production.py:34` (`BASE_URL`) | 경고(W003)만 나고 실행은 된다. 영향은 메일과 유저바 안의 관리 링크로, 체크리스트 밖이다 |
| R9 | `bakerydemo/settings/base.py:152` (`USE_L10N`) | 체크리스트에 날짜 표시 형식이 없다. 이 설정은 Django 5.0에서 없어졌지만, 남아 있어도 무시될 뿐이어서 실행은 막히지 않는다 |
| R10 | `bakerydemo/templates/base.html:42-43` (jQuery, bootstrap.js) | 판 올리기가 건드리지 않는 정적 파일이다. 다만 체크리스트 1의 ☰는 마무리 단계에서 `tests/browser_menu.py`로 반드시 확인한다 |
| R11 | `bakerydemo/base/wagtail_hooks.py:43,51,64`, `bakerydemo/base/blocks.py:59,66` (`fa-*` 아이콘) | 관리 화면 아이콘이라 범위 밖이다 |
| R12 | `bakerydemo/urls.py:5,24`, `bakerydemo/settings/base.py:66,78` | 독립 문제로 보지 않았다. 판 고정은 P1에 넣었다 |
