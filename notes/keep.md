# 유지할 기능 — 업그레이드 체크리스트

목표: Wagtail 8.1 · Django 6 · Python 3.12 (지금: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10).
범위: 유저가 쓰는 화면과 외부 연동 API. 관리 화면(`/admin/`)은 넣지 않는다.

각 기능의 첫 줄은 요청(`notes/request.md`)의 「유지할 기능」이다. 그 아래 항목은 레거시 사이트가 실제로 낸 값이다.
이 값은 기준점 커밋 `8c035fc`의 `tests/golden/`에 기록돼 있고, 올리는 동안 고치지 않는다.

## 1. 메뉴 — 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
- [ ] 위 메뉴 6개가 이 순서로 나온다: Breads `/breads/` · Locations `/locations/` · Blog `/blog/` · Gallery `/gallery/` · Contact Us `/contact-us/` · About `/about/`
- [ ] 모든 화면에 로고 "The Wagtail Bakery"가 있고, 누르면 홈 `/`으로 간다
- [ ] 홈에서 링크를 따라가면 닿는 화면 38곳이 원본과 같은 응답 코드를 낸다
  - 일반 화면은 200이다
  - 태그 링크 8개(`/blog/tags/yeast` 등)는 301로 끝에 `/`가 붙은 주소로 이동한다
- [ ] 좁은 화면(너비 375px)에서는 처음에 메뉴가 닫혀 있다. ☰를 누르면 6개 항목이 보이고, 항목을 누르면 해당 화면으로 이동한다
  - 확인한 화면: `/`, `/breads/`, `/blog/`, `/locations/`, `/contact-us/`

## 2. 블로그 — 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
- [ ] 글 목록이 이 순서로 나온다:
  1. The Great Icelandic Baking Show
  2. Desserts with Benefits
  3. Bread and Circuses
  4. The Joy of (Baking) Soda
  5. The Greatest Thing Since Sliced Bread
  6. Tracking Wild Yeast
- [ ] 태그 목록이 나오고, 태그를 누르면 "Viewing all blog posts by …"와 함께 그 태그의 글만 남는다
  - 예: fermentation → Tracking Wild Yeast, The Great Icelandic Baking Show

## 3. 빵 — 빵마다 원산지와 종류가 보인다
- [ ] 빵 목록에 11개가 한 쪽에 나오고(한 쪽에 12개까지), 항목마다 제목, Origin, Type이 보인다
  - 예: Anadama — Origin "United States (New England)", Type "Yeast bread"
- [ ] `?page=2`나 `?page=x`처럼 없거나 잘못된 쪽을 요청해도 오류 없이 같은 목록이 나온다
- [ ] 빵 상세 11곳 모두 Origin과 Type이 목록과 같은 값으로 나온다

## 4. 매장 — 영업시간과 영업 상태 문구가 보인다
- [ ] 매장 목록 6곳이 원본 순서대로 나온다
- [ ] 매장 상세마다 요일별 영업시간이 나온다. 휴무일은 "Closed"로 표시된다
- [ ] 영업 상태 문구는 "This location is currently open" 또는 "Sorry, this location is currently closed"이고, 시각별로 원본과 같은 쪽이 나온다
  - 기준 시각 5개: 월 10시, 화 10시, 토 12시, 일 10시, 월 23시
  - 원본에는 화요일과 목요일을 항상 "closed"로 판정하는 버그가 있다(요일 표기가 `TUE`와 `TUES`로 서로 다름). 이 버그도 원본 결과 그대로 유지한다

## 5. 검색 — 검색하면 맞는 글 · 빵 · 매장이 나온다
- [ ] `/search/?q=…`의 결과 건수와 순서가 같다. 결과마다 Blog post / Location / Bread 구분이 붙는다

  | 검색어 | 결과 | 결과 목록 |
  |---|---|---|
  | `bread` | 5건 | Black bread · 블로그 글 4개 |
  | `soda` | 3건 | 블로그 글 3개 |
  | `Iceland` | 7건 | |
  | `yeast` | 1건 | |
  | `baguette` | 1건 | |
  | `London`, `xyzzy` | 0건 | "No results found" |
  | 빈 검색어 | 0건 | "You didn't search for anything!" |

  ※ 레거시는 `bread`에 Bagel, `soda`에 Bammy도 냈다(6건 · 4건). 번호가 같은 이미지를 빵 페이지로 잘못 이은 레거시 버그라 따르지 않기로 정했다(`notes/problems.md` 「P8」, 2026-12-09). 기대값 `tests/golden/search.json`도 이에 맞춰 사람이 고쳤다

## 6. 문의 — 문의를 보내면 감사 화면이 뜬다
- [ ] `/contact-us/`에 폼 필드 5개가 나온다: subject, your_name, your_email, purpose(드롭다운: Comment/Question/Feedback), body
- [ ] 보내면 감사 화면이 뜬다: "Thanks! We've received your message and will get back to you shortly."
- [ ] 보낼 때마다 알림 메일이 1통 나간다

## 7. 외부 연동 API — /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
- [ ] 아래 응답의 항목 이름과 값이 원본 JSON과 완전히 같다
  - 목록: `/api/v2/pages/`(전체 31개, 20개씩), `?offset=20`
  - 타입 필터: `?type=blog.BlogPage&fields=*`, `?type=breads.BreadPage&fields=*`, `?type=locations.LocationPage&fields=*`
  - 상세: `/api/v2/pages/{id}/` 31개 전부

## 8. 데이터 — DB의 페이지와 이미지가 그대로다
- [ ] 페이지 31개, 이미지 37개다
- [ ] 각 페이지의 id, 경로, 제목, slug, URL, 공개 여부, 타입, 발행일이 같다
- [ ] 각 이미지의 id, 제목, 파일, 크기, 컬렉션이 같고, 이미지 파일이 디스크에 있다
- [ ] 앱 테이블(base·blog·breads·locations) 내용이 같다. 본문 StreamField도 포함한다

## 확인 방법
- 1~8 중 ☰ 메뉴를 뺀 전부: `python manage.py test tests --testrunner=tests.runner.CopyDBRunner`
- ☰ 메뉴: 사이트를 띄운 뒤 `uv run --with playwright python tests/browser_menu.py <url>`
- 레거시에서는 두 가지 모두 통과한다. 기준 DB는 `data/bakerydemodb.wagtail-2.16`에 복사해 두었다
