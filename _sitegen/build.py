from pathlib import Path
from datetime import date
from collections import defaultdict
from html import escape
from urllib.parse import quote
import os
import re
import shutil
import unicodedata
import markdown
import xml.etree.ElementTree as ET


# Configuration

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / '_site'
TITLE = os.getenv('BLOG_TITLE', 'My Blog')
BASE = os.getenv('BASE_URL', '').rstrip('/')

EXTENSIONS = ['extra', 'sane_lists', 'toc']


# URL and HTML helpers

def slug(s):
    s = unicodedata.normalize('NFKC', s).lower()
    return re.sub(r'[^\w]+', '-', s).strip('-') or 'untitled'


def url(p=''):
    return (
        BASE + '/'
        + quote(p.strip('/'), safe='/')
        + ('/' if p and not p.endswith(('.css', '.xml')) else '')
    )


def link(p, title):
    return (
        f'<a href="{escape(url(p), quote=True)}">'
        f'{escape(title)}</a>'
    )


def listing(items):
    return '<ul>' + ''.join(
        '<li>' + x + '</li>' for x in items
    ) + '</ul>'


def gp(g):
    return 'pages/' + '/'.join(map(slug, g))


# Discover Markdown files

pages = []
posts = []
groups = defaultdict(list)
seen = set()

for kind in ('pages', 'posts'):
    for f in sorted((ROOT / kind).rglob('*.md')):

        parts = f.relative_to(ROOT / kind).parts

        path = kind + '/' + '/'.join(
            slug(x) for x in (*parts[:-1], f.stem)
        )

        if path in seen:
            raise ValueError(f'Duplicate URL: {f}')

        seen.add(path)
        d = None

        if kind == 'posts':
            if (
                len(parts) != 4
                or not re.fullmatch(
                    r'\d{4}/\d{2}/\d{2}',
                    '/'.join(parts[:3])
                )
            ):
                raise ValueError(
                    f'Expected posts/YYYY/MM/DD/file.md: {f}'
                )

            d = date(*map(int, parts[:3]))

        item = dict(
            title=f.stem,
            path=path,
            date=d,
            file=f,
            parts=parts
        )

        (posts if d else pages).append(item)

        if not d:
            for i in range(1, len(parts)):
                groups[parts[:i]].append(item)


posts.sort(
    key=lambda x: (x['date'], x['title'].casefold()),
    reverse=True
)

for g in groups:
    if gp(g) in seen:
        raise ValueError(f'Duplicate group URL: {g}')

    seen.add(gp(g))


# Navigation

def child_groups(parent=()):
    return sorted(
        (g for g in groups if g[:-1] == parent),
        key=lambda g: g[-1].casefold()
    )


def child_pages(parent=()):
    return sorted(
        (x for x in pages if x['parts'][:-1] == parent),
        key=lambda x: x['title'].casefold()
    )


nav = listing(
    [link(gp(g), g[-1]) for g in child_groups()]
    + [
        link(x['path'], x['title'])
        for x in child_pages()
    ]
)


# Prepare output directory

if OUT.exists():
    shutil.rmtree(OUT)

OUT.mkdir()

written = []


# HTML page template

def write(path, title, body, toc='', show_title=True):

    dest = OUT / path / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)

    heading = (
        f'<h1>{escape(title)}</h1>'
        if show_title else ''
    )

    if toc:
        content = f'''
        <div class="article-layout">

            <aside class="article-toc"
                   aria-label="Table of contents">
                <details open>
                    <summary>On this page</summary>
                    {toc}
                </details>
            </aside>

            <article class="article-content">
                {heading}
                {body}
            </article>

        </div>
        '''
    else:
        content = heading + body

    body_class = 'has-toc' if toc else ''

    dest.write_text(f'''<!doctype html>
<html lang="en">

<head>
    <meta charset="utf-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1">

    <title>{escape(title)} | {escape(TITLE)}</title>

    <link rel="stylesheet"
          href="{escape(url('style.css'))}">

    <link rel="alternate"
          type="application/rss+xml"
          href="{escape(url('feed.xml'))}">
</head>

<body class="{body_class}">

    <header>
        <a class="brand" href="{escape(url())}">
            {escape(TITLE)}
        </a>

        <nav aria-label="Main navigation">
            {link('', 'Home')}

            <details>
                <summary>Pages</summary>
                {nav}
            </details>

            {link('posts', 'Posts')}
        </nav>
    </header>

    <main>
        {content}
    </main>

    <footer>
        {escape(TITLE)}
    </footer>

</body>
</html>
''', encoding='utf-8')

    written.append(path)


# Post links

def postlink(x):
    return (
        f'<time datetime="{x["date"]}">'
        f'{x["date"]}</time> '
        + link(x['path'], x['title'])
    )


# Recursive Markdown page map

def md_label(text):
    return re.sub(r'([\\\[\]`*_])', r'\\\1', text)


def md_link(path, title):
    return f'[{md_label(title)}](<{url(path)}>)'


def page_map(parent=(), depth=0):

    lines = []
    indent = '    ' * depth

    for g in child_groups(parent):

        lines.append(
            indent + '- ' + md_link(gp(g), g[-1])
        )

        lines.extend(page_map(g, depth + 1))

    for x in child_pages(parent):

        lines.append(
            indent + '- '
            + md_link(x['path'], x['title'])
        )

    return lines


# Archive grouped by year and month

years = defaultdict(lambda: defaultdict(list))

for x in posts:

    year = x['date'].year
    month = x['date'].month

    years[year][month].append(x)


def build_archive():

    if not posts:
        return '<p>No posts yet.</p>'

    result = []

    for year in sorted(years, reverse=True):

        months = years[year]
        count = sum(len(xs) for xs in months.values())

        result.append(
            '<details class="archive-year">'
            f'<summary>{year} ({count})</summary>'
        )

        for month in sorted(months, reverse=True):

            xs = months[month]
            label = date(year, month, 1).strftime('%B')

            result.append(
                '<details class="archive-month">'
                f'<summary>{label} ({len(xs)})</summary>'
                + listing(map(postlink, xs))
                + '</details>'
            )

        result.append('</details>')

    return ''.join(result)


archive = build_archive()


# Generate homepage Markdown

home_lines = []

intro = ROOT / 'intro.md'

if intro.exists():
    home_lines.append(
        intro.read_text(encoding='utf-8').strip()
    )
else:
    home_lines.append('# Overview')

home_lines.extend(['', '## Pages', ''])

if pages:
    home_lines.extend(page_map())
else:
    home_lines.append('No pages yet.')

home_lines.extend(['', '## Latest posts', ''])

if posts:
    for x in posts[:5]:
        home_lines.append(
            f'- {x["date"]} — '
            + md_link(x['path'], x['title'])
        )
else:
    home_lines.append('No posts yet.')

home_lines.extend([
    '',
    '## Archive',
    '',
    '<section class="archive">',
    archive,
    '</section>',
    '',
    '<p class="archive-link">'
    + link('posts', 'Browse all posts')
    + '</p>'
])

home_md = '\n'.join(home_lines)

# Keep the generated Markdown as a build artifact
(OUT / 'index.md').write_text(
    home_md,
    encoding='utf-8'
)

home_body = markdown.markdown(
    home_md,
    extensions=EXTENSIONS
)

write('', TITLE, home_body, show_title=False)


# Generate complete posts archive

write(
    'posts',
    'Posts',
    '<section class="archive">'
    '<h2>Archive</h2>'
    + archive
    + '</section>'
    '<h2>All posts</h2>'
    + (
        listing(map(postlink, posts))
        if posts else '<p>No posts yet.</p>'
    )
)


# Generate pages overview

write(
    'pages',
    'Pages',
    markdown.markdown(
        '\n'.join(page_map()) if pages else 'No pages yet.',
        extensions=EXTENSIONS
    )
)


# Generate subgroup landing pages

for g in groups:

    write(
        gp(g),
        g[-1],
        listing(
            [
                link(gp(h), h[-1])
                for h in child_groups(g)
            ]
            + [
                link(x['path'], x['title'])
                for x in child_pages(g)
            ]
        )
    )


# Generate individual pages and posts

for x in pages + posts:

    md = markdown.Markdown(
        extensions=EXTENSIONS,
        extension_configs={
            'toc': {
                'toc_depth': '1-6'
            }
        }
    )

    body = md.convert(
        x['file'].read_text(encoding='utf-8')
    )

    # Only posts with headings receive a TOC
    toc = (
        md.toc
        if x['date'] and md.toc_tokens
        else ''
    )

    if x['date']:
        body = (
            f'<p class="post-date">'
            f'<time datetime="{x["date"]}">'
            f'{x["date"]}</time></p>'
            + body
        )

    write(
        x['path'],
        x['title'],
        body,
        toc=toc
    )


# Copy stylesheet and media

shutil.copy(
    ROOT / '_sitegen/style.css',
    OUT / 'style.css'
)

if (ROOT / 'assets').exists():
    shutil.copytree(
        ROOT / 'assets',
        OUT / 'assets'
    )

(OUT / '.nojekyll').touch()


# Generate sitemap and RSS feed

if BASE.startswith(('https://', 'http://')):

    sm = ET.Element(
        'urlset',
        xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'
    )

    for p in written:
        ET.SubElement(
            ET.SubElement(sm, 'url'),
            'loc'
        ).text = url(p)

    ET.ElementTree(sm).write(
        OUT / 'sitemap.xml',
        encoding='utf-8',
        xml_declaration=True
    )

    rss = ET.Element('rss', version='2.0')
    ch = ET.SubElement(rss, 'channel')

    for k, v in [
        ('title', TITLE),
        ('link', url()),
        ('description', TITLE + ' posts')
    ]:
        ET.SubElement(ch, k).text = v

    from email.utils import formatdate
    from datetime import datetime, timezone

    for x in posts:

        el = ET.SubElement(ch, 'item')

        timestamp = datetime.combine(
            x['date'],
            datetime.min.time(),
            timezone.utc
        ).timestamp()

        for k, v in [
            ('title', x['title']),
            ('link', url(x['path'])),
            ('guid', url(x['path'])),
            ('pubDate', formatdate(timestamp, usegmt=True))
        ]:
            ET.SubElement(el, k).text = v

    ET.ElementTree(rss).write(
        OUT / 'feed.xml',
        encoding='utf-8',
        xml_declaration=True
    )


print(f'Generated {len(written)} pages')