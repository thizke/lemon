#!/usr/bin/env python3
"""Build the installable web app (PWA) in web/ from lemon-queens.html.
Run: python3 build_web.py <fonts.css from Google Fonts> [version]"""
import re, sys, os, shutil, urllib.request, hashlib, json
SRC = 'lemon-queens.html'; OUT = 'web'
css_path = sys.argv[1]; ver = sys.argv[2] if len(sys.argv) > 2 else 'dev'
os.makedirs(f'{OUT}/fonts', exist_ok=True); os.makedirs(f'{OUT}/icons', exist_ok=True)
# 1. Fonts, self-hosted (no request to Google: privacy), latin + latin-ext only.
css = open(css_path).read(); keep = []
for m in re.finditer(r'/\* ([a-z-]+) \*/\s*(@font-face \{.*?\})', css, re.S):
    sub, block = m.groups()
    if sub not in ('latin', 'latin-ext'): continue
    url = re.search(r'url\((https://[^)]+)\)', block).group(1)
    fam = re.search(r"font-family: '([^']+)'", block).group(1).lower()
    name = f'{fam}-{sub}.woff2'
    if not os.path.exists(f'{OUT}/fonts/{name}'):
        urllib.request.urlretrieve(url, f'{OUT}/fonts/{name}')
    keep.append(f'/* {sub} */\n' + block.replace(url, f'fonts/{name}'))
fontcss = '\n'.join(dict.fromkeys(keep))
# 2. Page: the artifact body wrapped in a full document.
body = open(SRC).read()
body = re.sub(r'<link rel="preconnect" href="https://fonts.googleapis.com">\n', '', body)
body = re.sub(r'<link rel="stylesheet" href="https://fonts.googleapis.com[^"]*">\n', f'<style>\n{fontcss}\n</style>\n', body)
body = body.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
head = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#10291f">
<meta name="description" content="Lemon Queens: a calm logic puzzle. One lemon in every row, column and colour patch.">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Lemon Queens">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icons/icon-180.png">
'''
reg = f'''<script>
if ('serviceWorker' in navigator) addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {{}}));
</script>
'''
page = head + body.replace('<title>Lemon Queens</title>', '<title>Lemon Queens</title>', 1)
page = page.replace("const APP_VERSION = 'dev';", f"const APP_VERSION = '{ver}';", 1)
# body content starts after the head-ish tags in the artifact; browsers tolerate it, but close properly:
page = page + reg + '</html>\n'
open(f'{OUT}/index.html', 'w').write(page)
# 3. Icons + manifest
for f in ('icon-192.png', 'icon-512.png', 'icon-180.png', 'lemon-queens-icon.svg'):
    shutil.copy(f'icons/{f}', f'{OUT}/icons/{f}')
json.dump({
  "name": "Lemon Queens", "short_name": "Lemon Queens", "start_url": "./", "scope": "./", "id": "./",
  "display": "standalone", "orientation": "portrait", "background_color": "#10291f", "theme_color": "#10291f",
  "description": "A calm logic puzzle with a squeeze of lemon.",
  "icons": [
    {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
    {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
    {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]
}, open(f'{OUT}/manifest.webmanifest', 'w'), indent=2)
# 4. Service worker: cache everything for offline play; a new version replaces the cache.
files = ['./', 'index.html', 'manifest.webmanifest'] + [f'icons/{f}' for f in os.listdir(f'{OUT}/icons')] + [f'fonts/{f}' for f in os.listdir(f'{OUT}/fonts')]
h = hashlib.sha1(page.encode()).hexdigest()[:8]
open(f'{OUT}/sw.js', 'w').write(f'''// Lemon Queens service worker: offline play. Version {ver} ({h}).
const CACHE = 'lq-{ver}-{h}';
const FILES = {json.dumps(sorted(files))};
self.addEventListener('install', (e) => {{ e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())); }});
self.addEventListener('activate', (e) => {{ e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())); }});
// Network first for the page (so updates arrive), cache first for the rest; fall back to cache offline.
self.addEventListener('fetch', (e) => {{
  if (e.request.method !== 'GET') return;
  const page = e.request.mode === 'navigate';
  e.respondWith(page
    ? fetch(e.request).then((r) => {{ const c = r.clone(); caches.open(CACHE).then((k) => k.put('index.html', c)); return r; }}).catch(() => caches.match('index.html'))
    : caches.match(e.request).then((hit) => hit || fetch(e.request)));
}});
''')
open(f'{OUT}/.nojekyll', 'w').write('')
print('built', ver, h, len(page), 'bytes;', len(files), 'cached files')
