"""메뉴: 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 — checked in a real browser (Chrome).

Start the site first (python manage.py runserver 127.0.0.1:8000), then:
    uv run --with playwright python tests/browser_menu.py [base_url]
Exits non-zero on failure.
"""
import sys

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8000'
PAGES = ['/', '/breads/', '/blog/', '/locations/', '/contact-us/']
ITEMS = ['Breads', 'Locations', 'Blog', 'Gallery', 'Contact Us', 'About']

with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome')
    failures = []
    for path in PAGES:
        page = browser.new_page(viewport={'width': 375, 'height': 800})
        page.goto(BASE + path)
        toggle = page.locator('button.navbar-toggle')
        menu = page.locator('#main-navigation')
        checks = {'toggle visible': toggle.is_visible(),
                  'menu hidden before click': not menu.is_visible()}
        toggle.click()
        menu.locator('a', has_text='About').wait_for(state='visible', timeout=3000)
        checks['menu items visible after click'] = all(
            menu.get_by_text(name, exact=True).first.is_visible() for name in ITEMS)
        menu.get_by_text('About', exact=True).first.click()
        page.wait_for_url(BASE + '/about/')
        checks['menu link navigates'] = True
        for name, ok in checks.items():
            print('%-4s %s: %s' % ('ok' if ok else 'FAIL', path, name))
            if not ok:
                failures.append((path, name))
        page.close()
    browser.close()

sys.exit(1 if failures else 0)
