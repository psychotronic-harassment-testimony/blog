from pathlib import Path
from datetime import date
from collections import defaultdict
from html import escape
from urllib.parse import quote
import os, re, shutil, unicodedata
import markdown
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / '_site'
TITLE = os.getenv('BLOG_TITLE', 'My Blog')
BASE = os.getenv('BASE_URL', '').rstrip('/')

def slug(s):
    s = unicodedata.normalize('NFKC', s).lower()
    return re.sub(r'[^\w]+', '-', s).strip('-') or 'untitled'

def url(p=''):
    return BASE + '/' + quote(p.strip('/'), safe='/') + ('/' if p and not p.endswith(('.css','.xml')) else '')

def link(p, title):
    return f'<a href="{escape(url(p), quote=True)}">{escape(title)}</a>'

def listing(items):
    return '<ul>' + ''.join('<li>'+x+'</li>' for x in items) + '</ul>'

pages, posts = [], []
groups = defaultdict(list)
seen = set()
for kind in ('pages','posts'):
    for f in sorted((ROOT/kind).rglob('*.md')):
        parts = f.relative_to(ROOT/kind).parts
        path = kind+'/'+'/'.join(slug(x) for x in (*parts[:-1], f.stem))
        if path in seen: raise ValueError(f'Duplicate URL: {f}')
        seen.add(path)
        d = None
        if kind == 'posts':
            if len(parts)!=4 or not re.fullmatch(r'\d{4}/\d{2}/\d{2}', '/'.join(parts[:3])): raise ValueError(f'Expected posts/YYYY/MM/DD/file.md: {f}')
            d = date(*map(int,parts[:3]))
        item = dict(title=f.stem,path=path,date=d,file=f,parts=parts)
        (posts if d else pages).append(item)
        if not d:
            for i in range(1,len(parts)):
                groups[parts[:i]].append(item)
posts.sort(key=lambda x:(x['date'],x['title'].casefold()),reverse=True)
def gp(g): return 'pages/'+'/'.join(map(slug,g))
for g in groups:
    if gp(g) in seen: raise ValueError(f'Duplicate group URL: {g}')
    seen.add(gp(g))
nav = listing([link(gp(g),g[-1]) for g in sorted(groups) if len(g)==1]+[link(x['path'],x['title']) for x in pages if len(x['parts'])==1])
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
written=[]
def write(path,title,body):
    dest=OUT/path/'index.html'; dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)} | {escape(TITLE)}</title><link rel="stylesheet" href="{escape(url('style.css'))}"><link rel="alternate" type="application/rss+xml" href="{escape(url('feed.xml'))}"></head><body><header><a class="brand" href="{escape(url())}">{escape(TITLE)}</a><nav aria-label="Main navigation">{link('', 'Home')}<details><summary>Pages</summary>{nav}</details>{link('posts','Posts')}</nav></header><main><h1>{escape(title)}</h1>{body}</main><footer>{escape(TITLE)}</footer></body></html>''',encoding='utf-8')
    written.append(path)
def postlink(x): return f'<time datetime="{x["date"]}">{x["date"]}</time> '+link(x['path'],x['title'])
months=defaultdict(list)
for x in posts: months[x['date'].strftime('%Y-%m')].append(x)
archive=''.join(f'<details><summary>{date.fromisoformat(m+"-01").strftime("%B %Y")} ({len(xs)})</summary>{listing(map(postlink,xs))}</details>' for m,xs in months.items())
write('', 'Welcome', '<h2>Latest posts</h2>'+listing(map(postlink,posts[:10]))+link('posts','All posts'))
write('posts','Posts','<section><h2>Archive</h2>'+archive+'</section><h2>All posts</h2>'+listing(map(postlink,posts)))
write('pages','Pages',nav)
for g,xs in groups.items():
    write(gp(g),g[-1],listing([link(gp(h),h[-1]) for h in sorted(groups) if h[:-1]==g]+[link(x['path'],x['title']) for x in xs if x['parts'][:-1]==g]))
for x in pages+posts:
    body=markdown.markdown(x['file'].read_text(encoding='utf-8'),extensions=['extra','sane_lists','toc'])
    write(x['path'],x['title'],(f'<p><time>{x["date"]}</time></p>' if x['date'] else '')+body)
shutil.copy(ROOT/'_sitegen/style.css',OUT/'style.css')
if (ROOT/'assets').exists(): shutil.copytree(ROOT/'assets',OUT/'assets')
(OUT/'.nojekyll').touch()
if BASE.startswith(('https://','http://')):
    sm=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for p in written: ET.SubElement(ET.SubElement(sm,'url'),'loc').text=url(p)
    ET.ElementTree(sm).write(OUT/'sitemap.xml',encoding='utf-8',xml_declaration=True)
    rss=ET.Element('rss',version='2.0'); ch=ET.SubElement(rss,'channel')
    for k,v in [('title',TITLE),('link',url()),('description',TITLE+' posts')]: ET.SubElement(ch,k).text=v
    from email.utils import formatdate
    from datetime import datetime, timezone
    for x in posts:
        el=ET.SubElement(ch,'item')
        for k,v in [('title',x['title']),('link',url(x['path'])),('guid',url(x['path'])),('pubDate',formatdate(datetime.combine(x['date'],datetime.min.time(),timezone.utc).timestamp(),usegmt=True))]: ET.SubElement(el,k).text=v
    ET.ElementTree(rss).write(OUT/'feed.xml',encoding='utf-8',xml_declaration=True)
print(f'Generated {len(written)} pages')
