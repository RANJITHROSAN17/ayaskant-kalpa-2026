#!/usr/bin/env python3
"""Check canonical metadata and sitemap consistency for GitHub Pages."""
from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://ranjithrosan17.github.io/ayaskant-kalpa-2026/'
PAGES = {
    'hub.html': 'hub.html',
    'ayaskant-poc-demo/': 'ayaskant-poc-demo/index.html',
    'pilot-console/': 'pilot-console/index.html',
    'ayaskant-comparison.html': 'ayaskant-comparison.html',
    'ayaskant-flightdeck/': 'ayaskant-flightdeck/index.html',
    'kalpa-ayaskant/dashboard.html': 'kalpa-ayaskant/dashboard.html',
}

class Metadata(HTMLParser):
    def __init__(self):
        super().__init__(); self.canonical=[]; self.description=[]; self.noindex=False; self.og={}
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag == 'link' and a.get('rel','').lower() == 'canonical': self.canonical.append(a.get('href'))
        if tag == 'meta':
            if a.get('name','').lower() == 'description': self.description.append(a.get('content',''))
            if a.get('name','').lower() in ('robots','googlebot') and 'noindex' in a.get('content','').lower(): self.noindex=True
            if a.get('property','').startswith('og:'): self.og[a['property']]=a.get('content','')

def main():
    errors=[]
    sitemap = ET.parse(ROOT/'sitemap.xml')
    found=[x.text for x in sitemap.findall('{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    expected=[BASE+url for url in PAGES]
    if len(found)!=len(set(found)) or set(found)!=set(expected): errors.append('sitemap URLs do not exactly match canonical pages')
    for url, filename in list(PAGES.items()) + [('hub.html','index.html')]:
        parser=Metadata(); parser.feed((ROOT/filename).read_text(encoding='utf-8'))
        canonical=BASE+url
        if parser.canonical != [canonical]: errors.append(f'{filename}: expected one canonical {canonical}')
        if len(parser.description)!=1 or not parser.description[0].strip(): errors.append(f'{filename}: missing or duplicate description')
        if parser.noindex: errors.append(f'{filename}: unexpectedly noindex')
        if parser.og.get('og:url') != canonical or not parser.og.get('og:title') or not parser.og.get('og:description'):
            errors.append(f'{filename}: incomplete Open Graph metadata')
        image=parser.og.get('og:image','')
        if not image.startswith(BASE) or not (ROOT / urlsplit(image).path.removeprefix('/ayaskant-kalpa-2026/')).is_file():
            errors.append(f'{filename}: invalid Open Graph image')
    if errors:
        print('\n'.join(errors), file=sys.stderr); return 1
    print(f'OK sitemap and metadata for {len(PAGES)} canonical pages plus root redirect')
    return 0

if __name__ == '__main__': sys.exit(main())
