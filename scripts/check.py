#!/usr/bin/env python3
"""Check generated internal links, downloads, metadata, and publication counts."""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.classes, self.scripts = [], [], [], []
        self.h1 = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        for attr in ('href', 'src'):
            if attr in attrs:
                self.links.append(attrs[attr])
        self.classes.extend(attrs.get('class', '').split())
        self.h1 += tag == 'h1'
        if tag == 'script':
            self.scripts.append(attrs.get('type'))


root = Path(__file__).resolve().parents[1]
site = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else root
data = json.loads((root / 'content.json').read_text())
page = Page()
page.feed((site / 'index.html').read_text())
assert page.h1 == 1, 'Expected one H1'
assert len(page.ids) == len(set(page.ids)), 'Duplicate IDs'
assert page.classes.count('publication') == len(data['publications'])
assert page.classes.count('manuscript') == len(data['manuscripts'])
assert all(t == 'application/ld+json' for t in page.scripts), 'Unexpected executable JavaScript'
for link in page.links:
    url = urlparse(link)
    if url.scheme or url.netloc:
        assert url.scheme in ('https', 'mailto'), f'Unexpected URL scheme: {link}'
        continue
    if url.path:
        assert (site / unquote(url.path)).is_file(), f'Missing local asset: {link}'
    elif url.fragment:
        assert url.fragment in page.ids, f'Missing anchor: {link}'
assert 'https://scholar.google.com/citations?user=uZMd4SAAAAAJ&hl=en' in page.links
if data.get('cv'):
    assert (site / data['cv']['path']).read_bytes().startswith(b'%PDF-'), 'Invalid CV PDF'
print(f'Passed: {len(page.links)} links, anchors and assets; article counts; Scholar URL; CV; semantic checks.')
