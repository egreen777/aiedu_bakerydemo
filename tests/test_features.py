"""Feature tests from notes/request.md ("유지할 기능").

Expected values live in tests/golden/ and were captured from the legacy site.
The ☰ mobile menu needs a real browser: see tests/browser_menu.py.
"""
import datetime
import json
import os
import re
from collections import deque
from unittest import mock

from django.conf import settings
from django.core import mail
from django.db import connection
from django.test import TestCase

from .golden import check, findall, text


def nav_links(content):
    nav = findall(r'<nav[^>]*id="main-navigation".*?</nav>', content)[0]
    return [[href, text(label)] for href, label in
            findall(r'<a href="([^"#]+)"[^>]*>(.*?)</a>', nav)]


class MenuTests(TestCase):
    """메뉴: 홈과 위 메뉴로 모든 화면에 간다."""

    def test_every_screen_reachable_from_home_and_menu(self):
        seen, queue, screens = {'/'}, deque(['/']), {}
        while queue:
            url = queue.popleft()
            response = self.client.get(url)
            content = response.content.decode()
            screens[url] = {
                'status': response.status_code,
                'logo_home': '<a href="/" class="logo">' in content,
                'menu': nav_links(content) if response.status_code == 200 else None,
            }
            if response.status_code != 200:
                continue
            for href in findall(r'href="(/[^"#?]*)"', content):
                if href.startswith(('/static/', '/media/', '/documents/', '/admin/')):
                    continue
                if href not in seen:
                    seen.add(href)
                    queue.append(href)
        check(self, 'menu_screens', screens)


class BlogTests(TestCase):
    """블로그: 글 목록 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다."""

    def titles(self, url):
        response = self.client.get(url, follow=True)  # a click follows redirects
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        return response, content, [text(t) for t in
                                   findall(r'<h2 class="blog-list-title">(.*?)</h2>', content)]

    def test_list_order_and_tag_filter(self):
        _, content, posts = self.titles('/blog/')
        tags = findall(r'<ul class="blog-tags[^"]*">(.*?)</ul>', content)[0]
        tag_links = findall(r'<a href="([^"]+)">(.*?)</a>', tags)
        result = {'index': posts, 'tags': {}}
        for href, label in tag_links:
            response, tag_content, tag_posts = self.titles(href)
            self.assertIn('Viewing all blog posts by', tag_content)
            result['tags'][href] = {'label': text(label), 'posts': tag_posts,
                                    'redirects': [list(r) for r in response.redirect_chain]}
        check(self, 'blog', result)


class BreadTests(TestCase):
    """빵: 빵마다 원산지와 종류가 보인다."""

    def test_origin_and_type_on_list_and_detail(self):
        result = {'list': {}, 'detail': {}}
        for page in ('1', '2', 'x'):
            content = self.client.get('/breads/?page=' + page).content.decode()
            result['list'][page] = [{
                'href': href,
                'title': text(findall(r'<h2>(.*?)</h2>', item)[0]),
                'meta': [text(li) for li in findall(r'<li>(.*?)</li>', item)],
            } for href, item in findall(
                r'<a href="([^"]+)" class="col-xs-12 col-md-6 bread-list-item">(.*?)</a>',
                content)]
        for href in sorted({b['href'] for items in result['list'].values() for b in items}):
            response = self.client.get(href)
            self.assertEqual(response.status_code, 200)
            meta = findall(r'<ul class="bread-meta">(.*)</ul>', response.content.decode())[0]
            result['detail'][href] = [
                [text(h), text(p)] for h, p in
                findall(r'<h4>(Origin|Type)</h4>\s*<p>(.*?)</p>', meta)]
        check(self, 'breads', result)


class FrozenDatetime(datetime.datetime):
    frozen = None

    @classmethod
    def now(cls, tz=None):
        return cls.frozen


class LocationTests(TestCase):
    """매장: 영업시간과 영업 상태 문구가 보인다."""

    MOMENTS = {
        'mon_10': datetime.datetime(2026, 12, 7, 10, 0),
        'tue_10': datetime.datetime(2026, 12, 8, 10, 0),
        'sat_12': datetime.datetime(2026, 12, 12, 12, 0),
        'sun_10': datetime.datetime(2026, 12, 6, 10, 0),
        'mon_23': datetime.datetime(2026, 12, 7, 23, 0),
    }

    def test_hours_and_open_status(self):
        index = self.client.get('/locations/').content.decode()
        hrefs = findall(r'<div class="col-md-6 location-list-item">\s*<a href="([^"]+)"', index)
        result = {'index': hrefs, 'pages': {}}
        for href in hrefs:
            page = {}
            for name, moment in self.MOMENTS.items():
                FrozenDatetime.frozen = moment
                with mock.patch('bakerydemo.locations.models.datetime', FrozenDatetime):
                    response = self.client.get(href)
                self.assertEqual(response.status_code, 200)
                content = response.content.decode()
                status = findall(r'<p class="stand-first">(.*?)</p>', content)
                page[name] = text(status[0])
                page['hours'] = [
                    [text(d), text(h)] for d, h in findall(
                        r'<span class="day">(.*?)</span>:\s*<span class="hours">(.*?)</span>',
                        content)]
            result['pages'][href] = page
        check(self, 'locations', result)


class SearchTests(TestCase):
    """검색: 검색하면 맞는 글 · 빵 · 매장이 나온다."""

    QUERIES = ['bread', 'yeast', 'London', 'Iceland', 'baguette', 'soda', 'xyzzy', '']

    def test_search_results(self):
        result = {}
        for q in self.QUERIES:
            response = self.client.get('/search/', {'q': q})
            self.assertEqual(response.status_code, 200)
            content = response.content.decode()
            body = findall(r'<h1>\s*Search results\s*</h1>(.*?)</main>', content)[0]
            result[q] = {
                'results': [[text(kind), href, text(title)] for kind, href, title in findall(
                    r'<h4>(.*?)<a href="([^"]+)">(.*?)</a>\s*</h4>', body)],
                'message': text(re.sub(r'<ul>.*</ul>', '', body)),
            }
        check(self, 'search', result)


class ContactTests(TestCase):
    """문의: 문의를 보내면 감사 화면이 뜬다."""

    def test_submit_shows_thank_you(self):
        form = self.client.get('/contact-us/').content.decode()
        fields = findall(r'<(?:input|select|textarea)[^>]*name="([^"]+)"', form)
        data = {
            'subject': 'Hello', 'your_name': 'Tester', 'your_email': 'tester@example.com',
            'purpose': 'Question', 'body': 'Do you sell rye?',
        }
        response = self.client.post('/contact-us/', data)
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        thanks = findall(r'<div class="container form-page-thanks">(.*?)</main>', content)
        check(self, 'contact', {
            'fields': fields,
            'thank_you': text(thanks[0]) if thanks else None,
            'emails_sent': len(mail.outbox),
        })


class ApiTests(TestCase):
    """외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다."""

    def get_json(self, url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, url)
        return json.loads(response.content)

    def test_pages_api(self):
        result = {}
        for url in ('/api/v2/pages/', '/api/v2/pages/?offset=20',
                    '/api/v2/pages/?type=blog.BlogPage&fields=*',
                    '/api/v2/pages/?type=breads.BreadPage&fields=*',
                    '/api/v2/pages/?type=locations.LocationPage&fields=*'):
            result[url] = self.get_json(url)
        ids = [item['id'] for url in ('/api/v2/pages/', '/api/v2/pages/?offset=20')
               for item in result[url]['items']]
        for page_id in ids:
            url = '/api/v2/pages/%d/' % page_id
            result[url] = self.get_json(url)
        check(self, 'api_pages', result)


class DataTests(TestCase):
    """데이터: DB의 페이지와 이미지가 그대로다."""

    PAGE_COLUMNS = ['id', 'path', 'depth', 'title', 'draft_title', 'slug', 'url_path', 'live',
                    'seo_title', 'show_in_menus', 'search_description',
                    'first_published_at', 'last_published_at']
    IMAGE_COLUMNS = ['id', 'title', 'file', 'width', 'height', 'collection_id']
    APP_PREFIXES = ('base_', 'blog_', 'breads_', 'locations_')

    def rows(self, sql):
        with connection.cursor() as cursor:
            cursor.execute(sql)
            names = [c[0] for c in cursor.description]
            out = []
            for row in cursor.fetchall():
                item = {}
                for name, value in zip(names, row):
                    if isinstance(value, str) and value[:1] in '[{':
                        try:
                            value = json.loads(value)
                        except ValueError:
                            pass
                    item[name] = value if value is None or isinstance(
                        value, (int, float, str, list, dict)) else str(value)
                out.append(item)
            return out

    def test_pages_images_and_content(self):
        pages = self.rows(
            'SELECT %s, ct.app_label || "." || ct.model AS type FROM wagtailcore_page p '
            'JOIN django_content_type ct ON ct.id = p.content_type_id ORDER BY p.id'
            % ', '.join('p.' + c for c in self.PAGE_COLUMNS))
        images = self.rows('SELECT %s FROM wagtailimages_image ORDER BY id'
                           % ', '.join(self.IMAGE_COLUMNS))
        for image in images:
            self.assertTrue(os.path.exists(os.path.join(settings.MEDIA_ROOT, image['file'])),
                            image['file'])
        with connection.cursor() as cursor:
            tables = sorted(t for t in connection.introspection.table_names(cursor)
                            if t.startswith(self.APP_PREFIXES))
        content = {t: self.rows('SELECT * FROM "%s" ORDER BY 1' % t) for t in tables}
        check(self, 'data', {'pages': pages, 'images': images, 'content': content,
                             'counts': {'pages': len(pages), 'images': len(images)}})
