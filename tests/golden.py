"""Golden values: what the legacy site (Wagtail 2.16) actually returned.

CAPTURE_GOLDEN=1 writes them (run once, on the legacy site only).
Otherwise tests compare against them. Never edit the golden files by hand.
"""
import html
import json
import os
import re

GOLDEN_DIR = os.path.join(os.path.dirname(__file__), 'golden')
CAPTURE = os.environ.get('CAPTURE_GOLDEN') == '1'


def check(testcase, name, actual):
    path = os.path.join(GOLDEN_DIR, name + '.json')
    actual = json.loads(json.dumps(actual))  # normalise tuples etc.
    if CAPTURE:
        os.makedirs(GOLDEN_DIR, exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(actual, f, ensure_ascii=False, indent=1, sort_keys=True)
            f.write('\n')
        return
    with open(path, encoding='utf-8') as f:
        expected = json.load(f)
    testcase.maxDiff = None
    testcase.assertEqual(actual, expected, 'differs from golden/%s.json' % name)


def text(fragment):
    """Visible text of an HTML fragment, whitespace collapsed."""
    fragment = re.sub(r'<[^>]+>', ' ', fragment)
    return ' '.join(html.unescape(fragment).split())


def findall(pattern, content):
    return re.findall(pattern, content, re.S)
