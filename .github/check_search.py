"""Check the static search metadata before publishing to GitHub Pages."""
from datetime import date
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree


class Head(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.canonicals = []
        self.meta = {}
        self.title = ''
        self.schema = []
        self.capture = None
        self.feed(path.read_text(encoding='utf-8').split('</head>')[0])

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == 'link' and fields.get('rel') == 'canonical':
            self.canonicals.append(fields['href'])
        if tag == 'meta':
            self.meta[fields.get('name') or fields.get('property')] = fields.get('content')
        if tag == 'title' or (tag == 'script' and fields.get('type') == 'application/ld+json'):
            self.capture = tag

    def handle_endtag(self, tag):
        if self.capture == tag:
            self.capture = None

    def handle_data(self, text):
        if self.capture == 'title':
            self.title += text
        if self.capture == 'script':
            self.schema.extend(json.loads(text)['@graph'])


origin = 'https://' + Path('CNAME').read_text().strip() + '/'
assert f'Sitemap: {origin}sitemap.xml' in Path('robots.txt').read_text()
assert 'noindex' in Head(Path('404.html')).meta['robots']
ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
paths = {origin + str(p)[:-len('index.html')]: p for p in Path('.').rglob('index.html')}
urls = []
for entry in ElementTree.parse('sitemap.xml').findall(ns + 'url'):
    urls.append(entry.findtext(ns + 'loc'))
    if entry.find(ns + 'lastmod') is not None:
        date.fromisoformat(entry.findtext(ns + 'lastmod'))
assert paths and sorted(paths) == sorted(urls), 'Sitemap must list each index page once'
titles, descriptions = set(), set()
for url, path in paths.items():
    head = Head(path)
    meta = head.meta
    assert head.canonicals == [url] and meta['og:url'] == url, path
    assert 'noindex' not in meta.get('robots', '').lower(), path
    assert head.title and head.title not in titles, path
    assert meta['description'] and meta['description'] not in descriptions, path
    titles.add(head.title)
    descriptions.add(meta['description'])
    assert meta['og:title'] == head.title and meta['og:description'] == meta['description'], path
    image = meta['og:image']
    assert image.startswith(origin) and Path(urlsplit(image).path.lstrip('/')).is_file(), path
    page = next(item for item in head.schema if item['@type'] == 'WebPage')
    assert page['url'] == url and page['name'] == head.title, path
    assert page['description'] == meta['description'] and page['image'] == image, path
    print('OK:', url)
