# 업그레이드를 막는 것과 깨질 수 있는 기능

목표: Wagtail 8.1 · Django 6 · Python 3.12 (지금: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10).

상태 표기:
- **확인됨**: 시험 업그레이드(Wagtail 8.1.1 · Django 6.0.11 · Python 3.12.16, DB 복사본 사용, 이후 기준점 `8c035fc`로 되돌림)에서 직접 본 결과
- **예상**: 코드와 판 변경 내용을 보고 추정한 것. 아직 실행해 보지 않았다

## 1. 올리기를 막는 것 (설치·실행 자체가 안 됨)

| # | 막는 것 | 근거(파일:줄) | 왜 막나 | 상태 |
|---|---|---|---|---|
| B1 | 판 고정 | `requirements/base.txt:1` `Django>=4.0,<4.1`, `:3` `wagtail>=2.16,<2.17`, `:5` `django-debug-toolbar<4` | 목표 판을 설치할 수 없다 | 확인됨 |
| B2 | 옛 Python 판 지정 | `runtime.txt:1` `python-3.10.2`, `Dockerfile:1` `python:3.9-slim`, `:33` | Wagtail 8.1은 Python 3.11 이상이 필요하다. 배포와 Docker 빌드가 옛 판으로 뜬다 | 예상 |
| B3 | `wagtailfontawesome` 패키지 | `requirements/base.txt:4`, `bakerydemo/settings/base.py:65`, `bakerydemo/templates/includes/head.html:30-31` | 설치된 1.1.4는 `wagtail.core`와 `pkg_resources`를 import한다. 최신 1.2.1도 같은 문제인지는 코드를 열어 보지 않아 모른다. 이 패키지를 빼면 유저 화면의 `{% fontawesome_css %}` 태그가 오류를 낸다 | 1.1.4는 확인됨, 1.2.1은 미확인 |
| B4 | `wagtail.core` 경로 | `bakerydemo/settings/base.py:60`, `bakerydemo/urls.py:9`, `bakerydemo/base/models.py:16-17`, `bakerydemo/blog/models.py:14-15`, `bakerydemo/breads/models.py:10-11`, `bakerydemo/locations/models.py:9,11`, `bakerydemo/search/views.py:5`, `bakerydemo/base/blocks.py:3`, `bakerydemo/base/templatetags/navigation_tags.py:3`, `bakerydemo/base/management/commands/load_initial_data.py:8` | 이 경로는 Wagtail 5.0에서 없어졌다. 앱을 불러오다 멈춘다 | 확인됨 |
| B5 | 옛 마이그레이션 파일의 `wagtail.core` | `bakerydemo/base/migrations/0001,0002`, `bakerydemo/blog/migrations/0001,0003`, `bakerydemo/breads/migrations/0001,0003`, `bakerydemo/locations/migrations/0001,0003` | `migrate`를 돌릴 때 import 오류가 난다 | 확인됨 |
| B6 | 편집 패널 API | `bakerydemo/blog/models.py:13,16,18`, `bakerydemo/breads/models.py:7,14`, `bakerydemo/locations/models.py:10,13`, `bakerydemo/base/models.py:8,19` (`edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`) | 이 모듈과 클래스는 Wagtail 5.0에서 없어졌다 | 확인됨 |
| B7 | `modeladmin` | `bakerydemo/settings/base.py:57`, `bakerydemo/base/wagtail_hooks.py:1-2,71-72` | Wagtail 6.0에서 본체에서 빠졌다. 같은 모델이 `@register_snippet`(`bakerydemo/base/models.py:26,85`, `bakerydemo/breads/models.py:19,40,62`)으로도 등록돼 있어서, Wagtail 내장 snippet 메뉴로 옮길 때 중복 등록이 충돌한다 | 확인됨 |
| B8 | 검색 기록 모델 경로 | `bakerydemo/search/views.py:6` `from wagtail.search.models import Query` | `Query`는 `wagtail.contrib.search_promotions`로 옮겨졌다 | 확인됨 |
| B9 | 운영 의존성 | `requirements/production.txt:2` `elasticsearch==5.5.3`, `:4-15` (`dj-database-url 0.4.1`, `psycopg2<3`, `whitenoise<5.1`, `boto3 1.9`, `botocore<1.13`, `django-storages<1.9`, `google-cloud-storage 1.20` 등) | 대부분 2019~2021년 판이다. Python 3.12와 Django 6에 맞는 설치 파일이 없거나 지원이 없을 가능성이 높다 | 예상 |
| B10 | Elasticsearch 5 백엔드 | `bakerydemo/settings/production.py:51,54` | `elasticsearch5` 백엔드는 현행 Wagtail에서 없어졌다. 운영 설정을 불러올 때 오류가 난다 | 예상 (운영 설정은 실행해 보지 않음) |

## 2. 올리면 깨질 수 있는 기능

| # | 기능 (`notes/keep.md` 절) | 근거(파일:줄) | 어떻게 깨질 수 있나 | 상태 |
|---|---|---|---|---|
| R1 | 검색 (5) | `bakerydemo/search/views.py:23-35`, `bakerydemo/breads/models.py:143-144` | 업그레이드 뒤 `bread`에서 Bagel이, `soda`에서 Bammy가 빠졌다. 원인은 아직 모른다. 검색 색인 재생성 문제로 의심하지만 가설일 뿐이다 | 확인됨 (원인 미확인) |
| R2 | 검색 기록 (화면에 안 보이는 결과) | `bakerydemo/search/views.py:38-41` | `Query` 모델이 다른 앱으로 옮겨지면서 마이그레이션이 기존 기록을 복사한다(`wagtailsearchpromotions.0004_copy_queries`). 옮긴 뒤 건수가 그대로인지는 확인하지 않았다 | 예상 |
| R3 | 푸터 아이콘, 모든 화면 (공통) | `bakerydemo/templates/includes/head.html:30-31`, `bakerydemo/templates/includes/footer.html:8-24` | B3 때문에 패키지를 빼면 Font Awesome CSS가 사라져 아이콘이 안 보인다. 같은 경로의 CSS와 폰트를 프로젝트에 남겨야 한다 | 예상 |
| R4 | 데이터: 본문 StreamField (8) | `bakerydemo/base/models.py:124,174,306,350`, `bakerydemo/blog/models.py:70`, `bakerydemo/breads/models.py:101`, `bakerydemo/locations/models.py:142` | Wagtail 5.0부터 StreamField가 JSON 저장 방식으로 바뀌었다. 2.16에서 8.1로 한 번에 건너뛰어도 복사본 DB에서 마이그레이션이 성공했고, 데이터 테스트도 통과했다 | 확인됨 (문제 없음). 운영 DB(PostgreSQL)는 미확인 |
| R5 | 문의 폼, 태그 (6 · 2) | `bakerydemo/base/models.py:342-365`, `bakerydemo/blog/models.py:42-48,74` | 라이브러리 기본값이 바뀌어 새 마이그레이션 두 개가 생긴다(`base 0007`: 폼 필드 choices·default·이메일 칸, `blog 0004`: 태그 FK). 이를 만들지 않으면 `makemigrations --check`가 실패한다(`.travis.yml:24`) | 확인됨 |
| R6 | 매장 영업 상태 (4) | `bakerydemo/locations/models.py:185-197` (`datetime.now()`, 요일 `%a`), `bakerydemo/settings/base.py:148,154` (`TIME_ZONE='UTC'`, `USE_TZ=True`) | 시각 판정이 서버 시계에 기대는 naive 판정이다. 판을 올려도 결과는 같았다(테스트 통과). 원래 있던 화·목요일 버그는 그대로 남는다 | 확인됨 (그대로 유지됨) |
| R7 | 모든 화면의 `self` 변수 (1 · 공통) | `bakerydemo/templates/base.html:7`, `bakerydemo/templates/includes/head.html:16-23`, `bakerydemo/templates/blog/blog_page.html:6`, `bakerydemo/templates/locations/location_page.html:14`, `bakerydemo/templates/base/gallery_page.html:5`, `bakerydemo/base/templatetags/navigation_tags.py:81` | 탭 제목, meta, 히어로 사진, 브레드크럼이 템플릿 변수 `self`에 기댄다. Wagtail 8.1에서도 `self`가 남아 있어 메뉴와 화면 테스트는 통과했다. 탭 제목, 히어로 사진, 브레드크럼은 테스트가 보지 않는다 | 일부 확인됨 |
| R8 | 설정 이름 바뀜 (화면에 안 보이는 결과) | `bakerydemo/settings/dev.py:8`, `bakerydemo/settings/production.py:34` (`BASE_URL`) | 이름이 `WAGTAILADMIN_BASE_URL`로 바뀌었다. 알림 메일과 유저바 안의 관리 링크가 틀어질 수 있다 | 확인됨 (경고 W003) |
| R9 | 사라진 설정 | `bakerydemo/settings/base.py:152` `USE_L10N = True` | Django 5.0에서 이 설정이 없어졌다. 날짜 표시 형식(블로그 발행일 등)에 영향이 없는지 봐야 한다. 시험 업그레이드에서 블로그 테스트는 통과했지만, 발행일 문자열은 테스트하지 않았다 | 예상 |
| R10 | ☰ 모바일 메뉴 (1) | `bakerydemo/templates/base.html:42-43` (jQuery 1.12.4, bootstrap.js 3.3.7) | Python 쪽 판 올리기와는 무관한 정적 파일이다. 다만 시험 업그레이드에서는 브라우저 확인을 돌리지 못했다 | 미확인 |
| R11 | 관리 메뉴 아이콘, 본문 블록 아이콘 | `bakerydemo/base/wagtail_hooks.py:43,51,64`, `bakerydemo/base/blocks.py:59,66` (`fa-*`) | Font Awesome 관리 아이콘이 없어지면 관리 화면의 아이콘이 빈칸이 된다. 관리 화면은 범위 밖이다 | 예상 |
| R12 | 디버그 툴바 | `bakerydemo/urls.py:5,24`, `bakerydemo/settings/base.py:66,78` | 판 고정(`<4`)을 풀어야 한다. 시험 업그레이드에서는 9.0.0으로 동작했다 | 확인됨 |

## 요약
- 막는 것은 판 고정과 옛 import 경로(B1~B8)가 핵심이다. 운영 쪽(B9, B10)은 개발 환경에서는 드러나지 않는다
- DB 마이그레이션(R4)은 걱정했던 것과 달리 한 번에 됐다
- 실제로 깨지는 것이 확인된 기능은 검색(R1) 하나다
